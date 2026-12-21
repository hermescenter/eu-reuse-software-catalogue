<!-- DRAFT - NOT SENT. For Fabio to review and send (#32). Recipients and addresses are kept outside git. -->
# E-mail to the members of the Digital Commons EDIC (draft)

**Subject:** An open index of the software European administrations publish and reuse: 42,958 records, all 27 Member States

Dear members of the Digital Commons EDIC,

I would like to introduce the **EU Reuse Software Catalogue** (<https://eureuse.eu>). It is an open, multilingual index of the open-source software that European public administrations publish and reuse, and we believe it is relevant to your work on digital commons.

In three weeks of work with AI agents under strict, published rules, we have built:

- **42,958 software records** from **54 catalogues and forges** and 115 public-sector forge organisations, covering **all 27 Member States**. The same software is matched across sources (mirrors, forks, the same product published twice).
- **Who publishes and who reuses what:** 1,900 public bodies, in-house IT companies and associations (including 318 in-house IT companies and cost-sharing bodies for IT in 26 Member States), and 417 documented cases of one administration reusing another's software, each with the source page and the date.
- **A health check of every source:** how easily machines can read and reuse each catalogue (API, exports, standard metadata, licences, federation).
- **The rules a public buyer must follow** before procuring software, in 28 jurisdictions.

Three findings may interest you:

1. Only **3%** of these records are in the EU OSS Catalogue, and only 8 of the 54 sources we read feed it.
2. The median source scores **50/100** for machine reuse. The gaps can be closed with small changes: an API or export, publiccode.yml, SPDX licences, stable identifiers.
3. Reuse between administrations is real but scattered across news items and project pages. Reading those pages at scale, with every quote checked against its source, is today the only way to collect the evidence.

Everything is open and can be re-run: the data is under CC BY 4.0 and the code under AGPL-3.0. Every machine-made fact is checked in code against its source, and every dataset produced by a language model is sampled again by a second model, with the agreement published.

- Roadmap, with what is done and what comes next: <https://eureuse.eu/en/roadmap/>
- Report, with what we built and what we learned: <https://eureuse.eu/en/report/>
- Contributing with your own AI agent: <https://eureuse.eu/en/contribute/>
- Data: <https://eureuse.eu/api/> · Code: <https://github.com/hermescenter/eu-reuse-software-catalogue>

Next, we are preparing a **minimum federation profile**: the smallest set of changes that lets any catalogue join a federated European index. It will come with a recommendation on how the European portal could integrate all these sources, and with a readiness record for each one.

We would value your view on three points:

- Which sources, in-house IT companies or cost-sharing bodies in your countries are we missing?
- Would the federation profile be useful as a shared reference for the EDIC members?
- Are you interested in using or co-maintaining this index as common infrastructure?

Contributions are welcome in any form, including from your own teams' AI agents, following the published rules.

Kind regards,

[Name, role]
[Organisation]
[Contact]
