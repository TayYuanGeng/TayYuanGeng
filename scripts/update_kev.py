"""Rewrites the CISA KEV section of README.md with the newest entries."""
import json, re, urllib.request
from pathlib import Path

FEED = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
COUNT = 5
README = Path(__file__).resolve().parent.parent / "README.md"

req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-kev"})
with urllib.request.urlopen(req, timeout=30) as r:
    vulns = json.load(r)["vulnerabilities"]

vulns.sort(key=lambda v: (v["dateAdded"], v["cveID"]), reverse=True)

rows = ["| CVE | Affected | Added | Ransomware use |", "|---|---|---|---|"]
for v in vulns[:COUNT]:
    cve = v["cveID"]
    what = f'{v["vendorProject"]} {v["product"]}'.replace("|", "/")
    ransom = "Known" if v.get("knownRansomwareCampaignUse") == "Known" else "Unknown"
    rows.append(f"| [{cve}](https://nvd.nist.gov/vuln/detail/{cve}) | {what} | {v['dateAdded']} | {ransom} |")

block = "<!-- KEV:START -->\n<div align=\"center\">\n\n" + "\n".join(rows) + "\n\n</div>\n<!-- KEV:END -->"
text = README.read_text(encoding="utf-8")
new = re.sub(r"<!-- KEV:START -->.*?<!-- KEV:END -->", block, text, flags=re.S)
if new != text:
    README.write_text(new, encoding="utf-8")
    print("README updated")
else:
    print("No change")
