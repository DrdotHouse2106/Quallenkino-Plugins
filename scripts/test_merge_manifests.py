"""Tests für merge_manifests.py (ohne Netz): python3 -m unittest discover -s scripts"""
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_manifests as m  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GUID_A = "aaaaaaaa-0000-0000-0000-000000000001"
GUID_B = "bbbbbbbb-0000-0000-0000-000000000002"
URL_A = "https://raw.githubusercontent.com/DrdotHouse2106/Plugin-A/main/manifest.json"
URL_B = "https://raw.githubusercontent.com/DrdotHouse2106/Plugin-B/main/manifest.json"
PAKET = b"paket"


def version(nummer, repo="Plugin-A", inhalt=PAKET):
    return {"version": nummer, "targetAbi": "10.11.0.0", "checksum": hashlib.md5(inhalt).hexdigest(),
            "sourceUrl": f"https://github.com/DrdotHouse2106/{repo}/releases/download/v{nummer}/p.zip"}


def plugin(guid, name, *versionen):
    return {"guid": guid, "name": name, "imageUrl": "https://example.org/alt.png", "versions": list(versionen)}


class EinzelteileTests(unittest.TestCase):
    def test_versionen_sortieren_nach_zahlen(self):
        versionen = [{"version": v} for v in ("1.9.0.0", "1.10.0.0", "1.2.0.0")]
        self.assertEqual([v["version"] for v in sorted(versionen, key=m.version_key, reverse=True)],
                         ["1.10.0.0", "1.9.0.0", "1.2.0.0"])

    def test_paketadressen_nur_aus_dem_konto_der_quelle(self):
        self.assertEqual(m.repo_prefixes(URL_A), ("https://github.com/drdothouse2106/", "https://raw.githubusercontent.com/drdothouse2106/"))
        with self.assertRaises(ValueError):
            m.repo_prefixes("https://example.org/DrdotHouse2106/x/main/manifest.json")

    def test_validate_lehnt_unvollstaendige_und_fremde_eintraege_ab(self):
        m.validate([plugin(GUID_A, "A", version("1.0.0.0"))], URL_A, {GUID_A})
        faelle = {
            "keine Liste": {"guid": GUID_A},
            "ohne versions": [{"guid": GUID_A, "name": "A"}],
            "ohne checksum": [plugin(GUID_A, "A", {k: v for k, v in version("1.0.0.0").items() if k != "checksum"})],
            "fremdes Konto": [plugin(GUID_A, "A", {**version("1.0.0.0"), "sourceUrl": "https://github.com/jemand/x/p.zip"})],
            "fremde GUID": [plugin(GUID_B, "B", version("1.0.0.0"))],
        }
        for name, plugins in faelle.items():
            with self.subTest(name), self.assertRaises(ValueError):
                m.validate(plugins, URL_A, {GUID_A})

    def test_nur_neue_versionen_werden_geladen_und_geprueft(self):
        plugins = [plugin(GUID_A, "A", version("1.1.0.0"), version("1.0.0.0"))]
        bekannt = {(GUID_A, "1.0.0.0", hashlib.md5(PAKET).hexdigest())}
        with mock.patch.object(m, "download", return_value=PAKET) as download:
            m.check_new_packages(plugins, bekannt, URL_A)
        download.assert_called_once_with(plugins[0]["versions"][0]["sourceUrl"])
        with mock.patch.object(m, "download", return_value=b"anderes paket"), self.assertRaises(ValueError):
            m.check_new_packages(plugins, bekannt, URL_A)

    def test_download_bricht_bei_zu_grossen_antworten_ab(self):
        antwort = mock.MagicMock()
        antwort.__enter__.return_value = antwort
        antwort.headers = {}
        antwort.read.return_value = b"x" * 11
        with mock.patch.object(m.urllib.request, "urlopen", return_value=antwort):
            with self.assertRaises(ValueError):
                m.download("https://example.org/datei", limit=10)
            self.assertEqual(m.download("https://example.org/datei", limit=11), b"x" * 11)


class LaufTests(unittest.TestCase):
    """Ganzer Lauf (main) in einem leeren Ordner, Quellen und Pakete kommen aus einem Wörterbuch."""

    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.ordner = Path(ordner.name)
        for name in ("SOURCES_FILE", "OVERRIDES_FILE", "OUTPUT_FILE"):
            patch = mock.patch.object(m, name, self.ordner / getattr(m, name).name)
            patch.start()
            self.addCleanup(patch.stop)
        self.quellen = {
            URL_A: [plugin(GUID_A, "Zebra", version("1.0.0.0"), version("1.10.0.0"), version("1.9.0.0"))],
            URL_B: [plugin(GUID_B, "ameise", version("2.0.0.0", "Plugin-B"))],
        }
        self.schreibe("sources.json", {"sources": [{"url": URL_A, "guids": [GUID_A.upper()]}, {"url": URL_B, "guids": [GUID_B]}]})

    def schreibe(self, name, inhalt):
        (self.ordner / name).write_text(json.dumps(inhalt), encoding="utf-8")

    def lauf(self):
        def fetch(url):
            if isinstance(self.quellen[url], Exception):
                raise self.quellen[url]
            return json.loads(json.dumps(self.quellen[url]))
        meldungen = io.StringIO()
        with mock.patch.object(m, "fetch", fetch), mock.patch.object(m, "download", return_value=PAKET), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(meldungen):
            self.assertEqual(m.main(), 0)
        return json.loads((self.ordner / "manifest.json").read_text(encoding="utf-8")), meldungen.getvalue()

    def test_fuehrt_quellen_zusammen_und_sortiert(self):
        katalog, meldungen = self.lauf()
        self.assertEqual([p["name"] for p in katalog], ["ameise", "Zebra"], "nach Namen, Groß-/Kleinschreibung egal")
        self.assertEqual([v["version"] for v in katalog[1]["versions"]], ["1.10.0.0", "1.9.0.0", "1.0.0.0"], "neueste zuerst")
        self.assertEqual(meldungen, "")
        self.assertTrue((self.ordner / "manifest.json").read_text(encoding="utf-8").endswith("]\n"))

    def test_overrides_ueberschreiben_felder_aber_keine_versionen(self):
        self.schreibe("overrides.json", {"_hinweis": "Text", GUID_A.upper(): {"imageUrl": "https://example.org/neu.png", "versions": []},
                                         "cccccccc-0000-0000-0000-000000000003": {"name": "gibt es nicht"}})
        katalog, _ = self.lauf()
        self.assertEqual(katalog[1]["imageUrl"], "https://example.org/neu.png")
        self.assertEqual(len(katalog[1]["versions"]), 3)
        self.assertEqual(katalog[0]["imageUrl"], "https://example.org/alt.png")
        self.assertEqual(len(katalog), 2)

    def test_gestoerte_quelle_behaelt_den_bisherigen_stand(self):
        self.lauf()
        self.quellen[URL_A] = OSError("nicht erreichbar")
        self.quellen[URL_B][0]["versions"].append(version("2.1.0.0", "Plugin-B"))
        katalog, meldungen = self.lauf()
        self.assertEqual([p["name"] for p in katalog], ["ameise", "Zebra"], "kein Plugin verschwindet")
        self.assertEqual(len(katalog[1]["versions"]), 3)
        self.assertEqual(katalog[0]["versions"][0]["version"], "2.1.0.0", "die andere Quelle wird trotzdem aktualisiert")
        self.assertIn("::warning::Quelle übersprungen", meldungen)

    def test_falsche_pruefsumme_und_fremde_guid_gelten_als_stoerung(self):
        vorher, _ = self.lauf()
        self.quellen[URL_A][0]["versions"].append({**version("1.11.0.0"), "checksum": "0" * 32})
        self.quellen[URL_B].append(plugin(GUID_A, "Untergeschoben", version("9.0.0.0", "Plugin-B")))
        katalog, meldungen = self.lauf()
        self.assertEqual(katalog, vorher)
        self.assertEqual(meldungen.count("::warning::"), 2)

    def test_unveraenderter_katalog_wird_nicht_neu_geschrieben(self):
        self.lauf()
        datei = self.ordner / "manifest.json"
        inhalt = datei.read_bytes()
        with mock.patch.object(Path, "write_text", side_effect=AssertionError("nicht schreiben")):
            self.lauf()
        self.assertEqual(datei.read_bytes(), inhalt)

    def test_sources_json_mit_doppelter_guid_oder_ohne_guids_bricht_ab(self):
        for quellen in ([{"url": URL_A, "guids": [GUID_A]}, {"url": URL_B, "guids": [GUID_A.upper()]}],
                        [{"url": URL_A, "guids": []}], [URL_A]):
            self.schreibe("sources.json", {"sources": quellen})
            with self.subTest(quellen=quellen), self.assertRaises(ValueError):
                m.load_sources()


class DateienImRepoTests(unittest.TestCase):
    """Die echten Dateien: sources.json, overrides.json, manifest.json und images/."""

    def test_sources_json_ist_gueltig(self):
        quellen = m.load_sources()
        self.assertTrue(quellen)
        for url, _ in quellen:
            self.assertTrue(url.startswith(m.ALLOWED_SOURCE_PREFIXES), url)

    def test_overrides_gehoeren_zu_einer_quelle_und_bilder_sind_vorhanden(self):
        guids = {g for _, gruppe in m.load_sources() for g in gruppe}
        overrides = {k: v for k, v in json.loads(m.OVERRIDES_FILE.read_text(encoding="utf-8")).items() if not k.startswith("_")}
        verwendet = set()
        for guid, felder in overrides.items():
            self.assertIn(guid.lower(), guids, "Override für ein Plugin, das keine Quelle liefert")
            bild = felder.get("imageUrl", "")
            if "/main/images/" in bild:
                verwendet.add(bild.rsplit("/", 1)[1])
                self.assertTrue((ROOT / "images" / bild.rsplit("/", 1)[1]).is_file(), bild)
        self.assertEqual({p.name for p in (ROOT / "images").iterdir()}, verwendet, "Bild in images/ ohne Verwendung in overrides.json")

    def test_manifest_json_besteht_die_eigene_pruefung(self):
        katalog = json.loads(m.OUTPUT_FILE.read_text(encoding="utf-8"))
        quellen = m.load_sources()
        for eintrag in katalog:
            url, guids = next(q for q in quellen if eintrag["guid"].lower() in q[1])
            m.validate([eintrag], url, guids)
        self.assertEqual([p["name"] for p in katalog], sorted((p["name"] for p in katalog), key=str.lower))


if __name__ == "__main__":
    unittest.main()
