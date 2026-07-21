# -*- coding: utf-8 -*-
"""Pure-stdlib worksheet precompute — writes JSON for offline use if needed."""
# Duplicate minimal calc used by converter — keep in sync with _convert_snk_wrp_sop.py
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = {}
for line in (ROOT / "dictionary" / "MASTER.md").read_text(encoding="utf-8").splitlines():
    if not line.startswith("| "):
        continue
    p = [x.strip() for x in line.strip("|").split("|")]
    if len(p) >= 9 and re.match(r"^[A-Z]{2}\d{3}$", p[0]):
        MASTER[p[0]] = tuple(map(float, p[4:9]))

def scale(rows):
    t = [0, 0, 0, 0, 0]
    detail = []
    for iid, g in rows:
        k, p, c, f, fib = MASTER[iid]
        row = [g, k*g/100, p*g/100, c*g/100, f*g/100, fib*g/100]
        detail.append((iid, *row))
        for i in range(5):
            t[i] += row[i+1]
    return detail, t

# smoke
_, t = scale([("DY001", 150), ("FR004", 80), ("SP005", 1)])
print(int(round(t[0])), round(t[1], 1))
