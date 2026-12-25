"""Swiss federal OSS catalogue (opensource.admin.ch, #38). The site is a static build over a developers-italia-api
instance (oss-catalog-api.ocp.cloudscale.puzzle.ch/v1), each entry with its raw publiccode.yml: same harvester as
Developers Italia. Non-EU source: counted in software totals, not in the 27-country count."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import h_developers_italia as di

API = "https://oss-catalog-api.ocp.cloudscale.puzzle.ch/v1"

if __name__ == "__main__":
    di.main("--refresh" in sys.argv, api=API, cid="ch-oss-catalog", cache="ch-oss-catalog", country="CH", pace=5)
