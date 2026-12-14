# Track X — Resources nobody could read

`mapping/ACCESS-FAILURES.md` and `mapping/data/access-failures.jsonl` list every URL that failed, which records depend on it and what we need from it. Regenerate with `python3 mapping/build_access_index.py`.

Retry ladder, record every attempt in `mapping/data/access-checks/<date>-<method>-<contributor>.json` as `[{url, method, access_scope, http/title per route, wayback, checked}]`:
1. plain HTTP with a browser user-agent (datacenter);
2. residential connection;
3. real browser (JS rendering);
4. Internet Archive copy (state the snapshot date; it is evidence of past content only).

`access_scope`: `ok`, `datacenter_blocked` (only residential works: itself a finding on public-sector accessibility), `blocked_everywhere`, `dead`. Read-only, ≥5 s between requests to the same host, no CAPTCHA solving, no login, no credential use.
