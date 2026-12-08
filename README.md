# Quallenkino-Plugins

[![Spendier mir einen Kaffee](https://img.shields.io/badge/☕_Spendier_mir_einen_Kaffee-PayPal-0070ba?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/DrdotHouse)

*[English version](README.en.md)*

Gemeinsames Plugin-Repository für alle Quallenkino-Plugins von DrdotHouse2106. Statt jedes Plugin-Repository einzeln einzutragen, genügt in Jellyfin **eine** Adresse.

## Enthaltene Plugins

| Plugin | Beschreibung | Quelle |
| --- | --- | --- |
| **Jellyfin Remote** | Fernbedienung und Mediathek-Browser für Smartphones unter `/remote/` | [Quallenkino-Fernbedienung](https://github.com/DrdotHouse2106/Quallenkino-Fernbedienung) |
| **Quallenkino** (Quallenkinoplugin für Jellyfin, früher Local Recommendations) | Persönliche Empfehlungen, Live-TV mit eigenem EPG-Anbieter, Erinnerungen, Profile und Oberfläche im Quallenkino-Stil | [Quallenkino-Empfehlungen](https://github.com/DrdotHouse2106/Quallenkino-Empfehlungen) |

## Installation

1. Im Jellyfin-Dashboard **Plugins → Repositories → „+“** wählen.
2. Name: `DrdotHouse2106`, URL:

   ```
   https://raw.githubusercontent.com/DrdotHouse2106/Quallenkino-Plugins/main/manifest.json
   ```
3. Unter **Plugins → Katalog** die gewünschten Plugins installieren und Jellyfin neu starten.

Hast du bisher die Repositories der einzelnen Plugins eingetragen, kannst du diese danach entfernen – die Plugins und ihre Einstellungen bleiben erhalten, Updates kommen dann über dieses Repository.

## So funktioniert es

- Jedes Plugin pflegt weiterhin seine eigene Repository-Datei in seinem eigenen GitHub-Repository.
- Die GitHub Action [`update-manifest.yml`](.github/workflows/update-manifest.yml) liest diese Dateien **stündlich** ein (GitHub kann zeitgesteuerte Läufe verzögern) und fügt sie zu `manifest.json` zusammen – außerdem nach jeder Änderung an `sources.json`, `overrides.json` oder dem Skript. Sofort aktualisieren: **Actions → Manifest aktualisieren → Run workflow**.
- Ein Plugin-Repository kann den Lauf nach einer Veröffentlichung selbst anstoßen, dann steht die neue Version nach wenigen Minuten im Katalog: im Release-Workflow als letzten Schritt `gh workflow run update-manifest.yml --repo DrdotHouse2106/Quallenkino-Plugins --ref main` aufrufen. Das eingebaute `GITHUB_TOKEN` reicht dafür nicht (es gilt nur für das eigene Repository); nötig ist ein fein abgestuftes Token, das nur für dieses Repository „Actions: Lesen und Schreiben“ darf, als Secret im Plugin-Repository. Ohne das greift der stündliche Lauf.
- Ist eine Quelle nicht erreichbar oder fehlerhaft, behalten ihre Plugins den bisherigen Stand – es verschwindet nie ein Plugin aus dem Katalog, und die übrigen Quellen werden trotzdem aktualisiert. Der Lauf zeigt dann eine Warnung.
- Neue Versionen werden vor der Aufnahme heruntergeladen und ihre MD5-Prüfsumme kontrolliert. Passt sie nicht zum Paket, wird die Quelle übersprungen. Heruntergeladen werden höchstens 5 MB je Repository-Datei und 100 MB je Paket; Größeres gilt als fehlerhaft.

## Logo und Beschreibung anpassen

In [`overrides.json`](overrides.json) lassen sich einzelne Felder eines Plugins (Schlüssel: GUID) dauerhaft überschreiben, z. B. `imageUrl`, `description` oder `overview`. Die Werte werden bei jedem Zusammenführen angewendet. Logos liegen im Ordner [`images/`](images/).

## Neues Plugin hinzufügen

In [`sources.json`](sources.json) einen Eintrag `{ "url": "<Adresse der Repository-Datei>", "guids": ["<GUID des Plugins>"] }` ergänzen und committen – die Action läuft dann automatisch. Eine GUID gehört genau einer Quelle: Liefert eine Quelle eine fremde GUID, wird sie übersprungen (so kann ein anderes Repository keine Versionen für ein fremdes Plugin unterschieben). Pakete (`sourceUrl`) müssen aus dem Repository der Quelle selbst kommen.

Lokal testen:

```bash
python3 -m unittest discover -s scripts   # Tests (ohne Netz)
python3 scripts/merge_manifests.py        # Katalog aus den Quellen neu erzeugen
```

Die Tests laufen auch bei jedem Pull Request und Push ([`tests.yml`](.github/workflows/tests.yml)). Sie prüfen das Skript und die Dateien hier: gültige `sources.json`, Overrides nur für vorhandene Plugins, jedes Bild in `images/` wird verwendet.

## Unterstützen

Die Entwicklung kostet Zeit und Geld (Server, Testgeräte, KI-Werkzeuge). Wenn dir das Projekt gefällt, freue ich mich über eine kleine Spende:

[![Spenden via PayPal](https://img.shields.io/badge/Spenden-PayPal-0070ba?logo=paypal&logoColor=white)](https://paypal.me/DrdotHouse)

### 🎮 Auch eine Zocker-Ader?

Dann ist vielleicht mein anderes Projekt genau das Richtige für dich: **[ZockerDB](https://zockerdb.de)** –
deine Spielesammlung an einem Platz. Spiele, Konsolen und Zubehör erfassen (auch per Barcode-Scan mit
dem Handy), bewerten und verwalten, mit Preisverlauf, Editionen und PAL/USK-Angaben. Direkt auf
[zockerdb.de](https://zockerdb.de) nutzen oder als [ZockerDB Basis](https://github.com/DrdotHouse2106/ZockerDBBasis) auf dem eigenen Server hosten.

## Lizenz

[GPL-3.0](LICENSE)
