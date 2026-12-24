"""Draws assets/htb.svg from HTB Sherlock progress.

With HTB_TOKEN set (an HTB App Token), it pulls live numbers from the API.
Without it, it uses the snapshot below.
"""
import json, os, urllib.request
from pathlib import Path

USER_ID = 2341205
API = f"https://labs.hackthebox.com/api/v4/user/profile/progress/sherlocks/{USER_ID}"
SNAPSHOT = {"challenge_owns": {"solved": 201, "total": 335},
            "challenge_categories": [
                {"name": "DFIR", "owned_flags": 125, "total_flags": 194},
                {"name": "Malware Analysis", "owned_flags": 53, "total_flags": 93},
                {"name": "SOC", "owned_flags": 6, "total_flags": 18},
                {"name": "Cloud", "owned_flags": 6, "total_flags": 12}]}

def fetch():
    token = os.environ.get("HTB_TOKEN")
    if not token:
        return SNAPSHOT
    req = urllib.request.Request(API, headers={"Authorization": f"Bearer {token}",
                                               "User-Agent": "profile-readme-htb-card",
                                               "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["profile"]

p = fetch()
solved, total = p["challenge_owns"]["solved"], p["challenge_owns"]["total"]
cats = sorted(p["challenge_categories"], key=lambda c: c["owned_flags"], reverse=True)[:4]

W, H, SEGS = 1000, 160, 30
F = 'font-family:Consolas,"DejaVu Sans Mono","Courier New",monospace'
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
     f'aria-label="Hack The Box: {solved} of {total} Sherlocks solved. '
     + ", ".join(f'{c["name"]} {c["owned_flags"]} of {c["total_flags"]}' for c in cats) + '">',
     f'<style>.c{{{F};fill:#ffb000}}.d{{fill:#a87400}}'
     '.s{opacity:0;animation:on .25s ease-out forwards}@keyframes on{to{opacity:1}}</style>',
     f'<rect width="{W}" height="{H}" fill="#000"/>']

# left: total
x0, lit = 110, round(solved / total * SEGS)
o.append(f'<text x="{x0}" y="38" class="c d" font-size="12" letter-spacing="3">HTB // SHERLOCKS SOLVED</text>')
o.append(f'<text x="{x0}" y="92" class="c" font-size="50" font-weight="700">{solved}'
         f'<tspan class="d" font-size="20" font-weight="400"> / {total}</tspan></text>')
seg, gap = 9, 3
for k in range(SEGS):
    on = k < lit
    fill = ("#ff3d3d" if k == lit - 1 else "#ffb000") if on else "#2a1d00"
    anim = f' class="s" style="animation-delay:{0.04*k:.2f}s"' if on else ""
    o.append(f'<rect x="{x0+k*(seg+gap)}" y="112" width="{seg}" height="14" fill="{fill}"{anim}/>')
o.append(f'<text x="{x0+SEGS*(seg+gap)+8}" y="124" class="c d" font-size="12">{solved*100//total}%</text>')

# right: categories
o.append('<path d="M520 30 V130" stroke="#3a2a00" stroke-dasharray="2 5"/>')
o.append('<text x="560" y="38" class="c d" font-size="12" letter-spacing="3">BY CATEGORY</text>')
bx, bw = 740, 140
for i, c in enumerate(cats):
    y = 64 + i * 22
    have, tot = c["owned_flags"], c["total_flags"]
    w = round(bw * have / tot) if tot else 0
    o.append(f'<text x="560" y="{y}" class="c" font-size="13">{c["name"].upper()}</text>')
    o.append(f'<rect x="{bx}" y="{y-10}" width="{bw}" height="10" fill="#2a1d00"/>')
    o.append(f'<rect x="{bx}" y="{y-10}" width="{w}" height="10" fill="#ffb000" class="s" style="animation-delay:{0.3+0.15*i:.2f}s"/>')
    o.append(f'<text x="{bx+bw+12}" y="{y}" class="c d" font-size="12">{have}/{tot}</text>')
o.append('</svg>')

Path(__file__).resolve().parent.parent.joinpath("assets", "htb.svg").write_text("\n".join(o), encoding="utf-8")
print(f"htb.svg written: {solved}/{total}")
