# Quallenkino-Plugins

[![Buy me a coffee](https://img.shields.io/badge/☕_Buy_me_a_coffee-PayPal-0070ba?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/DrdotHouse)

*[Deutsche Version](README.md)*

Combined plugin repository for all Jellyfin plugins by DrdotHouse2106 – add **one** URL to Jellyfin instead of one per plugin.

## Plugins

- **Jellyfin Remote** – smartphone remote control and library browser at `/remote/` ([source](https://github.com/DrdotHouse2106/Quallenkino-Fernbedienung))
- **Quallenkino** (Quallenkinoplugin für Jellyfin, formerly Local Recommendations) – personal recommendations, live TV with own guide provider, reminders, profiles and a Quallenkino-style UI ([source](https://github.com/DrdotHouse2106/Quallenkino-Empfehlungen))

## Installation

In the Jellyfin dashboard go to **Plugins → Repositories → "+"** and add

```
https://raw.githubusercontent.com/DrdotHouse2106/Quallenkino-Plugins/main/manifest.json
```

then install the plugins from the catalog and restart Jellyfin.

## How it works

Each plugin keeps its own repository file. The GitHub Action `update-manifest.yml` merges them into `manifest.json` every hour, after changes to `sources.json`, `overrides.json` or the script, and on demand via *Run workflow*. A plugin repository can trigger the run itself after a release (`gh workflow run update-manifest.yml --repo DrdotHouse2106/Quallenkino-Plugins --ref main` with a fine-grained token limited to this repository, "Actions: read and write", stored as a secret there; the built-in `GITHUB_TOKEN` cannot do this). Tests: `python3 -m unittest discover -s scripts` (also run on every pull request and push). If a source is unreachable or invalid, its plugins keep their previous state (nothing disappears) while the other sources are still updated; the run shows a warning. New versions are downloaded and their MD5 checksum is verified before they are added. Downloads are capped at 5 MB per repository file and 100 MB per package. To add a plugin, add `{ "url": "<repository file>", "guids": ["<plugin GUID>"] }` to `sources.json`; a GUID belongs to exactly one source (a source delivering another source's GUID is skipped), and packages must come from the source's own repository. Single fields such as logo or description can be overridden permanently in `overrides.json` (keyed by plugin GUID).

## Support the project

Development costs time and money (servers, test devices, AI tools). If you like the project, a small donation is very welcome:

[![Donate via PayPal](https://img.shields.io/badge/Donate-PayPal-0070ba?logo=paypal&logoColor=white)](https://paypal.me/DrdotHouse)

### 🎮 Got a gamer streak too?

Then my other project might be just right for you: **[ZockerDB](https://zockerdb.de)** – your game
collection in one place. Track games, consoles and accessories (including barcode scanning with your
phone), rate and manage them, with price history, editions and PAL/USK details. Use it directly at
[zockerdb.de](https://zockerdb.de) or self-host [ZockerDB Basis](https://github.com/DrdotHouse2106/ZockerDBBasis) on your own server.

## License

[GPL-3.0](LICENSE)
