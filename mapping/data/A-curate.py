"""Ownership curation: accept a forge account for an entity only if the account's own name/bio/blog identifies that body (reviewed by hand 2026-12-11).
high = account name+blog point at the entity's official domain; medium = name/bio identify the entity but no official domain; everything else rejected (name collisions: hackerspaces, universities, other places...)."""
import json, collections, re
H, M = "high", "medium"
ACC = {
"de-national-bundesrepublik-deutsch": {"bundestag": M},
"de-region-bayern": {"ldbv-by": H, "bycs-lp": M},
"de-region-berlin": {"technologiestiftung": M},
"de-region-brandenburg": {"bbnavi": M},
"de-region-thuringen": {"Landesarchiv-Thueringen": H},
"de-city-munchen": {"it-at-m": H},
"de-city-koln": {"StadtKoeln": H, "eGovCologne": M},
"de-city-stuttgart": {"stadtmessungsamt-stuttgart": H},
"de-inhouse-dataport": {"Dataport": H},
"de-inhouse-itdz-berlin": {"itdz-berlin": H},
"de-inhouse-amt-fur-digitalisierung": {"eGovCologne": M},
"de-inhouse-it-m-dienstleister-fur-": {"it-at-m": H},
"at-inhouse-bundesrechenzentrum-brz": {"BRZ-GmbH": H},
"nl-national-rijksoverheid-nederlan": {"MinBZK": H},
"nl-region-zeeland": {"ProvincieZeeland": H},
"nl-city-amsterdam": {"Amsterdam": H, "Computer-Vision-Team-Amsterdam": M},
"nl-city-rotterdam": {"Municipality-of-Rotterdam": H},
"nl-city-den-haag": {"Gemeente-DenHaag": H},
"nl-city-utrecht": {"GemeenteUtrecht": H},
"nl-city-nijmegen": {"GemeenteNijmegen": H},
"nl-inhouse-dimpact": {"Dimpact-Samenwerking": M},
"nl-inhouse-logius": {"Logius-standaarden": H, "pkioverheid": M},
"nl-inhouse-ictu": {"ICTU": H},
"nl-inhouse-vng-realisatie": {"VNG-Realisatie": H},
"nl-inhouse-belastingdienst-it": {"belastingdienst": H},
"nl-inhouse-wigo4it": {"wigo4it": H},
"be-national-belgique-federale-etat": {"Fedict": H},
"be-region-vlaanderen-flemish-regio": {"Informatievlaanderen": H},
"be-region-wallonie-region-wallonne": {"ewbs": M},
"be-city-antwerpen": {"digipolisantwerp": H},
"be-city-liege": {"VilleDeLiege": H},
"be-inhouse-smals": {"SmalsResearch": H, "smals-belgium": M},
"be-inhouse-digitaal-vlaanderen": {"Informatievlaanderen": H},
"be-inhouse-imio": {"IMIO": H},
"be-inhouse-etnic": {"etnic-elab": H},
"be-inhouse-digipolis-antwerpen": {"digipolisantwerp": H},
"be-inhouse-informatie-vlaanderen": {"Informatievlaanderen": H},
"lu-national-grand-duche-de-luxembo": {"opendatalu": M},
"fr-national-republique-francaise-e": {"numerique-gouv": H, "etalab": H, "betagouv": H, "suitenumerique": H},
"fr-region-bretagne": {"geobretagne": M},
"fr-region-pays-de-la-loire": {"datapaysdelaloire": M},
"fr-city-lyon": {"grandlyon": H},
"fr-city-nantes": {"nantesmetropole": H},
"fr-city-strasbourg": {"Ville-Eurometropole-Strasbourg": H},
"fr-inhouse-megalis-bretagne": {"megalis-bretagne": H},
"fr-inhouse-gip-recia": {"GIP-RECIA": H},
}
# in-house companies discovered through a region's results and accepted by hand
EXTRA = [("at","inhouse","Daten-Verarbeitung-Tirol GmbH (DVT)","Land Tirol",{"dvtirol":H},"IT-Dienstleister des Landes Tirol (bio of the account)")]
cache = json.load(open("urlcache.json"))
def acct(u):
    m = re.match(r"https?://(?:www\.)?github\.com/([^/?#]+)", u, re.I); return m.group(1) if m else None
rs = [json.loads(l) for l in open("entities-A.jsonl")]
stats = collections.defaultdict(lambda: collections.Counter())
for r in rs:
    acc = {}
    for key, v in ACC.items():
        if r['id'].startswith(key): acc.update({k.lower(): x for k, x in v.items()})
    keep, good = [], collections.OrderedDict()
    for e in r["evidence"]:
        a = acct(e["url"]) if e["type"] == "forge" else None
        c = cache.get(e["url"], {})
        for src in e["source"].split(","):
            if e["type"] == "forge" and src in ("chatgpt","deepseek"):
                s = stats[src]; s["forge_urls_proposed"] += 1
                if not e["exists"]: s["not_existing"] += 1
                elif a and a.lower() in acc: s["accepted"] += 1
                else: s["exists_but_not_owned_or_not_verified"] += 1
            elif src in ("chatgpt","deepseek"):
                s = stats[src]; s["other_urls_proposed"] += 1
                if not e["exists"]: s["not_existing"] += 1
        if e["type"] == "forge" and e["exists"] and a and a.lower() in acc:
            e["confidence"] = acc[a.lower()]; e["ownership"] = "account name/bio/blog identifies the body"; good[a.lower()] = f"https://github.com/{c.get('forge',{}).get('login',a)}"
        else:
            e["confidence"] = "low"
            if e["type"] == "forge" and e["exists"]: e["ownership"] = "rejected: account does not identify this body"
    r["forge_urls"] = list(good.values())
    r["oss_status"] = "publishes" if good else "none-found"
    if not good and r["level"] != "inhouse" and not r["evidence"]: r["oss_status"] = "none-found"
rs.append  # keep
for cc, lvl, name, owner, accs, note in EXTRA:
    rs.append({"id":f"{cc}-inhouse-{re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')}","country":cc.upper(),"level":lvl,"name":name,"name_local":name,"population_or_rank":None,"parent_id":None,"website":"https://www.dvt.at/","oss_status":"publishes",
      "forge_urls":[f"https://github.com/{k}" for k in accs],"catalogue_refs":[],"inhouse_operator":{"name":name,"legal_form":"GmbH","term_local":"IT-Dienstleister des Landes","url":"https://www.dvt.at/","owners":[owner],"serves":["Tirol"]},
      "evidence":[{"url":f"https://github.com/{k}","type":"forge","date":"2026-12-11","confidence":v,"exists":True,"source":"github-search","ownership":note} for k,v in accs.items()],"llm_runs":[],"notes":"found via GitHub search for the region; legal form/owner from the account bio, not verified against the company register"})
tot = collections.Counter((r["country"], r["level"], r["oss_status"]) for r in rs)
json.dump({k: dict(v) for k, v in stats.items()}, open("hallucination-stats.json", "w"), indent=1)
with open("entities-A.curated.jsonl", "w") as f:
    for r in rs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print({k: dict(v) for k, v in stats.items()})
print(sum(1 for r in rs if r["oss_status"]=="publishes"), "publish of", len(rs))
