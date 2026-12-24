# Automated URL review (scraper + LLM)

Issue #21. Every reachable URL proposed by the multi-LLM sweep (`mapping/data/llm-sweep-candidates.jsonl`) is read by a scraper and interpreted by an LLM. **There is no human review step** (maintainers' decision, 14/12/2026): quality comes from the checks in code below, and every result keeps its evidence so anyone can re-check it.

## What it answers per URL

- what the URL is (catalogue, forge organisation, software page/repository, initiative or policy, organisation home, news, association, error);
- who runs it (organisation, type, country);
- whether it leads to open-source software published or reused by public administrations;
- each software: name, what it does (English), repository, homepage, licence, publisher, whether it is shown as open source, **who reuses it** (organisation, country, role: user / co-developer / maintainer / funder / community member), with verbatim quotes and the page they come from;
- whether it is a catalogue worth harvesting (size, machine-readable access).

## How

1. **Fetch** (`review.py`): robots.txt honoured, ≥5 s between requests to the same host, datacenter first and residential line only when blocked; pages built by JavaScript are rendered once with headless Chrome; up to 3 same-site links that look like software/catalogue pages are followed; GitHub/GitLab organisations, groups and repositories are read through the forge API (repository list, licence, archived flag, README). No login, no CAPTCHA. E-mail addresses and phone numbers are masked before the model sees the text. Raw material is cached in `raw/` (git-ignored).
2. **Read** with `claude -p` and a JSON schema (model in `URLREVIEW_MODEL`, default `claude-sonnet-5-5`). The model is told to answer only from the material, never from memory.
3. **Check in code**: each `evidence_quote` must occur in the fetched text (normalised whitespace and quotes); each repository URL must be among the fetched links or forge API results, or be confirmed by the GitHub API; reuser quotes are checked one by one (`evidence_ok`). An item that fails is kept in `url-review.jsonl` with `checks` and `supported: false`, and is not exported.
4. **Export** (`export.py`, offline): items that are supported, shown as open source and linked to a public body (publisher or a checked reuser) → `mapping/data/url-review-software.jsonl` and `mapping/software/listings-url-review-<date>.jsonl` (picked up by `build_software.py`). Items published by private companies are only counted (ground rule 4). Catalogues and forge organisations with ≥5 items → `mapping/data/url-review-catalogues.jsonl` (harvest candidates).

```bash
python3 mapping/url-review/review.py --workers 3          # resumable; new URLs first, then known ones
python3 mapping/url-review/review.py --urls URL [URL ...]  # one or a few sweep URLs
python3 mapping/url-review/review.py --leads mapping/discovery/leads-<date>-<CC>.jsonl  # discovery leads (#36)
python3 mapping/url-review/export.py                      # seconds
```

## Limits

- A URL that is a PDF, DOCX or ODT document is read as text (pdftotext, first 60 pages; document XML). A page that only links to a PDF is still read as the page, not the PDF.
- The LLM can still misjudge the *type* of a publisher or reuser; the quote it relied on is always stored next to it.
- Cross-check by a second model on a sample is the next step (track Q).
