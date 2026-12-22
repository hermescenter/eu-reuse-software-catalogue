#!/bin/bash
# Polite one-pass fetch of OpenTechHub alternative pages (#31) into a cache OUTSIDE git.
# Usage: mapping/opentechhub/crawl.sh [cache_dir]   (hub_index.json must exist: see README.md)
# 7 s between requests, resumable, stops on 429/5xx. No licence is published: the copies are for analysis only.
UA="EUReuseCatalogueBot/0.1 (+https://eureuse.eu/en/join/)"
CACHE=${1:-$HOME/.cache/eu-reuse-oth}; OUT=$CACHE/detail; mkdir -p "$OUT"
for slug in $(python3 -I -c "import json;[print(i['slug']) for i in json.load(open('$CACHE/hub_index.json'))]"); do
  [ -s "$OUT/$slug.html" ] && continue
  code=$(curl -sSL -A "$UA" --max-time 60 -o "$OUT/$slug.tmp" -w "%{http_code}" "https://www.opentechhub.io/$slug/")
  echo "$(date -Is) $slug $code"
  if [ "$code" = 200 ]; then mv "$OUT/$slug.tmp" "$OUT/$slug.html"; else rm -f "$OUT/$slug.tmp"; case $code in 429|5*) echo "STOP $code"; exit 1;; esac; fi
  sleep 7
done
echo ALL DONE
