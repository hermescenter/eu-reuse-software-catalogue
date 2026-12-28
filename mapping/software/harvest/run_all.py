"""Run every track-S harvester (cached raw data are reused; pass --refresh to re-fetch everything).
Slow ones (Comptoir details ~70 min, openCoDE directory ~1 h, EU OSS Catalogue via headless Chrome ~3-4 h,
OpenCatalogi ~900 MB download) can be run on their own: python3 h_<name>.py [--refresh]."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = [["h_developers_italia.py"], ["h_sill.py"], ["h_comptoir.py", "--details"], ["h_offentligkod.py"], ["h_dpg.py"],
         ["h_opencatalogi.py"], ["h_gitlab_forges.py"], ["h_opencode_directory.py"], ["h_os2.py"], ["h_nl_oss_register.py"],
         ["h_code_gouv_fr.py"], ["h_code_overheid_nl.py"], ["h_ch_oss_catalog.py"], ["h_opencode_swiss.py"], ["h_github_orgs.py"], ["h_eu_oss.py"],
         # added 2026-12-27 (small sources, minutes each; h_pt_snig.py is a scope check, not a harvester: 0 software records)
         ["h_at_a_sit_plus.py"], ["h_bg_dev_portal.py"], ["h_fr_openmairie.py"], ["h_lu_lhc_code.py"], ["h_se_skr_dela.py"],
         ["h_si_nio.py"], ["h_eu_floss_pso_ospos.py"]]
for s in STEPS:
    cmd = [sys.executable, os.path.join(HERE, s[0])] + s[1:] + (["--refresh"] if "--refresh" in sys.argv else [])
    print(">>", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode: print("!! failed:", s[0], flush=True)
