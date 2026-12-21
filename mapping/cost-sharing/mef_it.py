#!/usr/bin/env python3
"""Italian leads for #30 from the MEF census of public holdings (Dipartimento dell'Economia, open data).

Source: https://www.de.mef.gov.it/it/attivita_istituzionali/partecipazioni_pubbliche/open_data_partecipazioni/dati_partecipazioni_2023.html
(file dati_partecipazioni_anno_<year>.csv, one row per holding administration x held body; free reuse citing the source).

Keeps every held body that is still active and
  * declares ATECO division 62 (software, IT consulting) or 63 (information services, data processing, hosting), or
  * has an IT name (informatica, telematica, digitale, ICT, sistema informativo), outside education/research divisions;
and is publicly controlled: direct public shares adding up to >= 50 %, or a declared control type (analogous,
joint or sole control). For each body it records the holding administrations (organisations only: these are public
bodies), their category and share, the declared legal form, ATECO division, region and staff, as reported to the MEF.

Output: mapping/cost-sharing/leads-it-mef.jsonl (sorted, deterministic). The CSV is cached outside git
(~/.cache/eu-reuse-cost-sharing/mef/). Run: python3 mapping/cost-sharing/mef_it.py [--year 2023]
"""
import argparse, collections, csv, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser("~/.cache/eu-reuse-cost-sharing/mef")
PAGE = "https://www.de.mef.gov.it/it/attivita_istituzionali/partecipazioni_pubbliche/open_data_partecipazioni/dati_partecipazioni_{y}.html"
CSV = "https://www.de.mef.gov.it/modules/documenti_it/attivo_patrimonio/partecipazioni_{y}/dati_partecipazioni_anno_{y}.csv"
IT_ATECO = ("PRODUZIONE DI SOFTWARE", "ATTIVITÀ DEI SERVIZI D'INFORMAZIONE")
IT_NAME = re.compile(r"INFORMATIC|INFORMATIK|TELEMATIC|\bICT\b|DIGITAL[EI]?\b|SISTEM[AI] INFORMATIV|INNOVAPUGLIA|\bDATI\b", re.I)
NOT_IT_ATECO = ("ISTRUZIONE", "RICERCA SCIENTIFICA", "ATTIVITÀ DI SERVIZI FINANZIARI", "ATTIVITÀ AUSILIARIE DEI SERVIZI FINANZIARI")


def num(s):
    try: return float((s or "").replace(".", "").replace(",", ".")) if "," in (s or "") else float(s)
    except ValueError: return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--year", default="2023"); a = ap.parse_args()
    path = os.path.join(CACHE, f"partecipazioni_{a.year}.csv")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["curl", "-sfL", "-A", "EU-Reuse-Software-Catalogue research (read-only)", "-m", "600", "-o", path, CSV.format(y=a.year)], check=True)
    rows = list(csv.DictReader(open(path, encoding="latin-1"), delimiter=";"))
    by = collections.defaultdict(list)
    for r in rows:
        by[re.sub(r"[^0-9A-Za-z]", "", r["Partecipata Codice Fiscale"]) or r["Partecipata Denominazione"].strip()].append(r)
    out = []
    for cf, rs in by.items():
        r0 = rs[0]
        if r0["Partecipata Stato Giuridico"] != "Attiva" or r0["Partecipata Nazione"].upper() not in ("ITALIA", "ITALY", ""):
            continue
        ateco = r0["Partecipata Divisione ATECO"]
        name = re.sub(r"\s+", " ", r0["Partecipata Denominazione"].strip(" '\""))
        is_it = ateco.startswith(IT_ATECO) or (IT_NAME.search(name) and not ateco.startswith(NOT_IT_ATECO))
        if not is_it:
            continue
        members, seen = [], set()
        for r in rs:
            k = re.sub(r"[^0-9A-Za-z]", "", r["Amministrazione Codice Fiscale"])
            if k in seen: continue
            seen.add(k)
            members.append({"name": re.sub(r"\s+", " ", r["Amministrazione Denominazione"].strip()), "tax_code": k,
                            "category": r["Amministrazione Categoria"], "region": r["Amministrazione Regione Sede"].title(),
                            "direct_share_pct": num(r["Quota partecipazione diretta (%)"]),
                            "indirect": (r["Partecipazione indiretta"] or "").strip() or None})
        direct = round(sum(m["direct_share_pct"] or 0 for m in members), 2)
        controls = sorted({(r["Tipo controllo"] or "").strip() for r in rs} - {"", "nessuno"})
        if direct < 50 and not controls:
            continue
        out.append({"lead_id": "it-mef-" + cf, "country": "IT", "region": r0["Partecipata Regione Sede"].title(),
                    "province": r0["Partecipata Provincia Sede"].title(), "municipality": r0["Partecipata Comune Sede"].title(),
                    "name": name, "tax_code": cf, "founded": r0["Partecipata Anno di costituzione"] or None,
                    "legal_form_declared": r0["Partecipata Forma Giuridica"], "ateco_division": ateco, "staff": num(r0["Partecipata Numero di addetti"]),
                    "control_types": controls, "public_direct_share_pct": direct, "member_count": len(members),
                    "member_categories": dict(collections.Counter(m["category"] for m in members).most_common()),
                    "members": sorted(members, key=lambda m: (-(m["direct_share_pct"] or 0), m["name"])),
                    "source": {"url": PAGE.format(y=a.year), "file": CSV.format(y=a.year), "reference_year": a.year,
                               "publisher": "Ministero dell'Economia e delle Finanze, Dipartimento dell'Economia", "date": "2026-12-21"},
                    "proposed_by": "mef-census"})
    out.sort(key=lambda x: (-x["member_count"], x["name"]))
    with open(os.path.join(HERE, "leads-it-mef.jsonl"), "w", encoding="utf-8") as f:
        for x in out: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"{len(out)} Italian leads from the MEF census {a.year} ({sum(1 for x in out if x['ateco_division'].startswith(IT_ATECO))} ATECO 62/63)")


if __name__ == "__main__":
    main()
