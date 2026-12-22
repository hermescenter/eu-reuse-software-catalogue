<!-- DRAFT - NOT SENT (#12). For Fabio to review and send. Channels: outreach/eu-oss/CHANNELS.md. Numbers from mapping/eu-oss/coverage.json and audit.json, 21/12/2026. -->
# Note to the EU OSS Catalogue team (draft)

**Subject:** What the EU OSS Catalogue does not see yet, and how to close the gap: open data from 54 public-sector catalogues

Dear Interoperable Europe and EU OSS Catalogue team,

The **EU Reuse Software Catalogue** (<https://eureuse.eu>) is an open and reproducible index of the open-source software that European public administrations publish and reuse. We built it to complement the EU OSS Catalogue, not to replace it. We would like to share what we measured about the EU OSS Catalogue, so that it can cover more of what exists.

## What we measured (21 December 2026)

- We read **54 public catalogues and forges in all 27 Member States** and matched them into **42,958 software records**. Of these, **3.0%** are in the EU OSS Catalogue.
- The share is low partly because most forge repositories are not products. The gap among *curated* software is more telling. Of the **2,130 active software records listed by curated national catalogues**, **1,713 are not in the EU OSS Catalogue**. Examples are La Suite Docs, Drive and Meet, Chamilo and Element, each listed by three or more national catalogues.
- Only **8 of the 54 sources** feed the catalogue. Another 14 reach it indirectly.
- **272 of the 1,286 entries (21%) have a `publiccode.yml` that no longer validates.** Such an entry is never updated again, so its version and status stay frozen. In 87 cases, another catalogue already shows a newer version.
- **Sync loss per provider:**
  - Developers Italia reaches the catalogue 96% of the time.
  - Offentligkod.se reaches it 18% of the time: most of its entries are not repository URLs.
  - Avoinkoodi.fi reaches it 2% of the time: its repositories have no `publiccode.yml`.
- **Forges without a plugin:** Forgejo and Gitea forges (Codeberg, code.overheid.nl) cannot be read at all.
- **Machine access:** automated readers get HTTP 429 and a JavaScript challenge, and there is no public API or feed. The catalogue scores 41/100 on our 18 machine-reuse criteria.

All of this comes with a method and data that anyone can check: the [gaps report](https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/GAPS.md), [how the catalogue works](https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/HOW-IT-WORKS.md) (read from the portal's open code) and the [coverage page](https://eureuse.eu/en/eu-oss/).

## Three concrete proposals

1. **Federate more sources, with a lighter entry rule.**
   - Accept catalogue entries that already carry structured metadata, not only repositories with a valid `publiccode.yml`.
   - Add a Forgejo/Gitea plugin.
   - Keep entries whose file stopped validating up to date, and flag them instead of freezing them.

   We can give the list of missing curated software, ready for the `conf` repository.
2. **Open a read API and a change feed** (a JSON export, an updated-since filter), and let polite, identified crawlers through. We drafted a [patch proposal](https://github.com/hermescenter/eu-reuse-software-catalogue/tree/main/proposals/eu-oss-api) on the module's own code.
3. **Agree a minimum federation profile** that every national catalogue can meet: an API or export, `publiccode.yml`, SPDX licences and stable identifiers. We are drafting it as an open proposal. We would value Interoperable Europe's and the publiccode.yml Steering Committee's input before it is final.

We would be glad to present the data in a short call, or during the EU Open Source Week in Brussels (Policy Summit on 29 January, FOSDEM on 30–31 January 2027). Everything we publish is open (data under CC BY 4.0, code under AGPL-3.0), and corrections are welcome.

Kind regards,

[Name, role]
[Organisation]
[Contact]
