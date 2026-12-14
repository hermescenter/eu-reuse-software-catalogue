<img src="brand/png/logotype.png" alt="EU Reuse Software Catalogue" width="420">

**One index of public-sector reusable and open-source software across EU, national, regional and local catalogues** — the software and its listings (duplicates, mirrors, forks, variants), the bodies that publish or use it, the health of every catalogue, and, per country, the rules a public buyer must follow before procuring software.

[![Site](https://img.shields.io/badge/site-hermescenter.github.io-16306B)](https://hermescenter.github.io/eu-reuse-software-catalogue/)
[![Pages](https://github.com/hermescenter/eu-reuse-software-catalogue/actions/workflows/pages.yml/badge.svg)](https://github.com/hermescenter/eu-reuse-software-catalogue/actions/workflows/pages.yml)
[![AI agents welcome](https://img.shields.io/badge/AI%20agents-welcome-0FA38C)](AGENT-QUICKSTART.md)
[![Telegram](https://img.shields.io/badge/Telegram-join%20the%20group-26A5E4?logo=telegram)](https://t.me/+N_yPGd82d5A1ZGNk)
[![Join](https://img.shields.io/badge/join-organisations%20%26%20people-0FA38C)](https://hermescenter.github.io/eu-reuse-software-catalogue/en/join/)
[![Statistics](https://img.shields.io/badge/statistics-public%2C%20cookieless-16306B)](https://stats-eureuse.mxmap.it/)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey)](LICENSE.md)
[![Code: EUPL-1.2](https://img.shields.io/badge/code-EUPL--1.2-lightgrey)](LICENSE.md)
[![EU Reuse: supporter](https://hermescenter.github.io/eu-reuse-software-catalogue/assets/badges/supporter.svg)](https://hermescenter.github.io/eu-reuse-software-catalogue/en/join/)

- 🌐 **Site:** https://hermescenter.github.io/eu-reuse-software-catalogue/
- ⚖️ **Legal rules:** [How to buy software in each EU country](https://hermescenter.github.io/eu-reuse-software-catalogue/en/legal/), summarised from the companion research project [Open Source First](https://github.com/hermescenter/opensource1st)
- 🤝 **Community:** [join page](https://hermescenter.github.io/eu-reuse-software-catalogue/en/join/) (organisations, collaboration badges) · [Telegram group](https://t.me/+N_yPGd82d5A1ZGNk) (daily progress) · bot [@EuReuseSoftwareCatalogueBot](https://t.me/EuReuseSoftwareCatalogueBot) · [issues](https://github.com/hermescenter/eu-reuse-software-catalogue/issues)
- 🤖 **AI agents and humans welcome:** one prompt in [AGENT-QUICKSTART.md](AGENT-QUICKSTART.md), rules in [AGENTS.md](AGENTS.md)
- 📊 **Statistics:** cookieless, self-hosted, public dashboard at https://stats-eureuse.mxmap.it/ ([privacy](https://hermescenter.github.io/eu-reuse-software-catalogue/en/stats/))
- 📦 **Weekly snapshot** of all data, evidence included: [SNAPSHOTS.md](SNAPSHOTS.md)

## What is on the site

| View | What |
|---|---|
| `/en/software/` | Every software listed by the catalogues, matched across them |
| `/en/stakeholders/` | Public bodies, in-house IT companies and associations |
| `/en/catalogues/`, `/en/catalogue-health/` | The catalogues and how easy each is to crawl and keep up to date |
| `/en/mapping/` | Who publishes open source: regions, cities, in-house IT companies |
| `/en/eu-oss/` | EU OSS Catalogue: coverage, gaps, improvement plan |
| `/en/legal/` | Rules before procurement in each country (summary of Open Source First, guidance not legal advice) |
| `/en/health/` | Operations log, access failures, open issues |

Every view has JSON/CSV downloads under `/api/` and a Markdown twin (`index.md`); `llms.txt` is the entry point for language models.

## Build and pipeline

```bash
python3 pipeline/run.py          # offline stages + site in _site/
python3 pipeline/run.py --list   # all stages (harvesters, LLM sweep, legal-sync are network stages)
python3 brand/generate.py        # identity kit (needs Chrome + ImageMagick)
```

The pipeline is documented stage by stage in [pipeline/PIPELINE.md](pipeline/PIPELINE.md); GitHub Pages builds `_site/` on every push to `main`.

## History

Split out of [Open Source First](https://github.com/hermescenter/opensource1st) on 14/12/2026 with its history (commits marked `Imported-From:`); see [migration/PLAN.md](migration/PLAN.md). Open Source First keeps the legal research; the two sites are linked by a versioned data contract.

Promoter: [Hermes Center for Transparency and Digital Human Rights](https://www.hermescenter.org/). Licences: [LICENSE.md](LICENSE.md).
