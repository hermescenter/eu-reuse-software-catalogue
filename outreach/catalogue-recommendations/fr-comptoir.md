# Comptoir du Libre: recommendations for federation readiness

**DRAFT – not sent – 27/12/2026** · source `fr-comptoir` · addressee: ADULLACT, organisation level (https://adullact.org/contact) · #27, #12

The Hermes Center, a non-profit association, runs the EU Reuse Software Catalogue (https://eureuse.eu). We measured how easily machines can copy the Comptoir and keep it in sync, against a draft federation profile (F1–F14, https://eureuse.eu/en/federation/).

## What works well

- A public JSON API without a key, readable by a plain HTTP client, with a stable id, page and last-update date for all 816 entries.
- A daily open-data export on data.gouv.fr under CC0 (JSON and CSV, last file dated 26/12/2026), with links to SILL, Wikidata, Wikipedia and Framalibre.
- Reviews and declared users, which few catalogues hold.

A correction on our side: our audit of 13/12/2026 recorded "no licence for the metadata" and missed this export. Your page `/en/pages/opendata`, read today, says "all free software present on Comptoir du Libre website are available in a JSON format export" on data.gouv.fr. We will fix our record (F7 and the bulk criterion).

## Suggested improvements, in order

1. **F2 – check repository links.** Of 809 distinct repositories we tested, 71% answered publicly: 126 were gone, 19 asked for a login, 90 were not readable as a git repository; 18 are archived. Run a monthly link check and flag archived or broken links. *Benefit:* users always reach the code. *Effort:* low to medium.
2. **F6 – licences as SPDX identifiers.** 12% of declared values are valid SPDX (the licence list uses names such as "GNU LGPL"). Add a `spdx_id` field to `/api/v1/licenses.json` and to the export. *Benefit:* licences comparable across catalogues. *Effort:* low (one mapping table for the licence list).
3. **F7/F13 – make the open data easy to find.** State the CC0 licence in the site footer and the API responses, and clarify `robots.txt`, which today reads `Disallow: /api/` for all crawlers. Allow the API, or point to the export there. *Benefit:* reusers take the daily file and leave the site alone. *Effort:* low.
4. **F14 – say that records are curated.** Add `"basis": "curated"` and, where a project has one, the `url` its publiccode.yml declares. *Benefit:* readers can tell a catalogue's description from the project's own. *Effort:* low.
5. **F12 – an English summary per entry.** *Benefit:* visibility outside France. *Effort:* medium.

## What we measured

- Audit score 47/100 (access 75, freshness 75, quality 17, openness 33), to be revised upward after the correction above: https://eureuse.eu/en/catalogue-health/#c-fr-comptoir
- Must items F2, F5, F14 open, F6 partial; F7 recorded as missing by mistake.
- Origin: 816 records written by the catalogue (curated).
- Entries read on 13/12/2026; today we read only `robots.txt`, the home page, the open-data page and the dataset description, and did not call the API.

## Offer

We can send the list of unreachable repositories and a proposed name-to-SPDX table. If we misread anything else, please tell us and we will correct the public record.

Hermes Center – EU Reuse Software Catalogue
