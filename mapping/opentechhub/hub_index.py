#!/usr/bin/env python3
"""Fetch the OpenTechHub hub listing (#31) into a cache OUTSIDE git and build hub_index.json.

Usage: python3 -I mapping/opentechhub/hub_index.py [cache_dir]   (default ~/.cache/eu-reuse-oth)
Reads /hub/, /hub/page/N/ and /service-providers/ (>= 7 s between requests). Keeps per item
only slug, name and category slugs (no review text). Then run crawl.sh and analyse.py.
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

UA = "EUReuseCatalogueBot/0.1 (+https://eureuse.eu/en/join/)"
BASE = "https://www.opentechhub.io"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def main():
    cache = Path(sys.argv[1] if len(sys.argv) > 1 else "~/.cache/eu-reuse-oth").expanduser()
    raw = cache / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    items, n = {}, 1
    while True:
        page = get(f"{BASE}/hub/" if n == 1 else f"{BASE}/hub/page/{n}/")
        (raw / ("p_hub" if n == 1 else f"hub_{n}")).write_text(page)
        for a in re.findall(r'<article class="post[^"]*".*?</article>', page, re.S):
            m = re.search(r'<h3[^>]*>\s*<a href="/([^"/]+)/"[^>]*>([^<]+)<', a)
            if m:  # cards without a link are client-side templates
                items[m.group(1)] = {"slug": m.group(1), "name": m.group(2).strip(),
                                     "cats": re.findall(r'href="/hub/\?category=([^"]+)"', a)}
        time.sleep(7)
        if f"/hub/page/{n + 1}/" not in page:
            break
        n += 1
    (raw / "sp_1").write_text(get(f"{BASE}/service-providers/"))
    json.dump(list(items.values()), open(cache / "hub_index.json", "w"), indent=0)
    print(f"{len(items)} alternatives on {n} hub pages -> {cache / 'hub_index.json'}")


if __name__ == "__main__":
    main()
