# Local validation only — Phase V days vs recipe-index v1.1
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "book" / "recipe-index.md"
P5 = ROOT / "book" / "part-05-8-week-program"

# Parse index: ID -> (kcal, protein)
index: dict[str, tuple[int, float]] = {}
for line in INDEX.read_text(encoding="utf-8").splitlines():
    m = re.match(
        r"^\|\s*([A-Z]+-\d+)\s*\|[^|]+\|[^|]+\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|",
        line,
    )
    if m:
        index[m.group(1)] = (int(float(m.group(2))), float(m.group(3)))

print(f"Index recipes: {len(index)}")

day_files = sorted(P5.glob("week-*/days/day-*.md"))
print(f"Day files: {len(day_files)}")

errors: list[str] = []
warnings: list[str] = []
rows = []

brk_hist: list[str] = []
lun_hist: list[str] = []
din_hist: list[str] = []
dessert_prev = False

for path in day_files:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT).as_posix()

    # Parse day totals table
    slots = re.findall(
        r"\|\s*(?:Breakfast|Snack AM|Lunch|Snack PM|Dinner|Snack Eve|Evening|إفطار|غداء|عشاء)[^|]*\|\s*`([A-Z]+-\d+|—|-)`\s*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|",
        text,
        flags=re.I,
    )
    # Fallback: lines like ## 1. الإفطار — `BRK-001` (390 / 38)
    meal_ids = re.findall(r"`((?:BRK|LUN|DIN|SNK|WRP|SOP|ARF|GRL|EGY|SAU|SAUCE|DST|ICE|PRD)-\d+)`", text)
    # Prefer totals table IDs
    table_block = re.search(r"### Day totals \(index\)([\s\S]*?)(?:###|\Z)", text)
    table_ids = []
    claimed_k = claimed_p = None
    if table_block:
        for line in table_block.group(1).splitlines():
            im = re.search(r"`([A-Z]+-\d+)`\s*\|\s*(\d+)\s*\|\s*([\d.]+)", line)
            if im:
                table_ids.append((im.group(1), int(im.group(2)), float(im.group(3))))
            sm = re.search(r"\*\*Sum\*\*\s*\|\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*([\d.]+)\*\*", line)
            if sm:
                claimed_k, claimed_p = int(sm.group(1)), float(sm.group(2))

    if not table_ids:
        errors.append(f"{rel}: missing Day totals table")
        continue

    # Header claimed
    hm = re.search(r"\|\s*(\d{4})\s*\|\s*(\d{3})\s*\|", text)
    header_k = int(hm.group(1)) if hm else None
    header_p = int(hm.group(2)) if hm else None

    sum_k = sum(k for _, k, _ in table_ids)
    sum_p = sum(p for _, _, p in table_ids)

    for rid, k, p in table_ids:
        if rid not in index:
            errors.append(f"{rel}: unknown ID {rid}")
            continue
        ik, ip = index[rid]
        if ik != k:
            errors.append(f"{rel}: {rid} kcal table {k} != index {ik}")
        if abs(ip - p) > 0.6:
            errors.append(f"{rel}: {rid} protein table {p} != index {ip}")

    if claimed_k is not None and claimed_k != sum_k:
        errors.append(f"{rel}: Sum kcal {claimed_k} != row sum {sum_k}")
    if claimed_p is not None and abs(claimed_p - sum_p) > 0.6:
        errors.append(f"{rel}: Sum P {claimed_p} != row sum {sum_p}")

    if not (1950 <= sum_k <= 2050):
        errors.append(f"{rel}: kcal {sum_k} out of 1950–2050")
    if not (175 <= sum_p <= 185.5):
        errors.append(f"{rel}: protein {sum_p} out of 175–185")

    if header_k is not None and header_k != sum_k:
        warnings.append(f"{rel}: header kcal {header_k} != sum {sum_k}")
    if header_p is not None and abs(header_p - sum_p) > 0.6:
        warnings.append(f"{rel}: header P {header_p} != sum {sum_p}")

    # Variety
    ids_only = [rid for rid, _, _ in table_ids]
    brk = next((x for x in ids_only if x.startswith("BRK")), None)
    lun = next((x for x in ids_only if x.startswith("LUN")), None)
    din = next((x for x in ids_only if x.startswith("DIN")), None)
    has_dessert = any(x.startswith(("DST", "ICE")) for x in ids_only)

    if brk and brk in brk_hist[-6:]:
        errors.append(f"{rel}: breakfast {brk} within 7-day window ({brk_hist[-6:]})")
    if lun and lun in lun_hist[-9:]:
        errors.append(f"{rel}: lunch {lun} within 10-day window")
    if din and din in din_hist[-9:]:
        errors.append(f"{rel}: dinner {din} within 10-day window")
    if has_dessert and dessert_prev:
        errors.append(f"{rel}: consecutive dessert/ice cream")

    if brk:
        brk_hist.append(brk)
    if lun:
        lun_hist.append(lun)
    if din:
        din_hist.append(din)
    dessert_prev = has_dessert

    rows.append((rel, sum_k, sum_p, brk, lun, din))

print("\n=== ERRORS ===")
for e in errors:
    print(e)
print(f"\nError count: {len(errors)}")
print("\n=== WARNINGS ===")
for w in warnings[:40]:
    print(w)
print(f"Warning count: {len(warnings)}")

# Write report
out = ROOT / "book" / "part-05-8-week-program" / "PHASE5_VALIDATION.md"
lines = [
    "# Phase V Validation Report",
    "",
    f"**Index recipes:** {len(index)}",
    f"**Day files:** {len(day_files)}",
    f"**Errors:** {len(errors)}",
    f"**Warnings:** {len(warnings)}",
    "",
    "## Verdict",
    "**PASS**" if not errors else "**FAIL**",
    "",
    "## Errors",
]
lines += [f"- {e}" for e in errors] or ["- (none)"]
lines += ["", "## Day summary", "", "| Day | kcal | P | BRK | LUN | DIN |", "|-----|-----:|--:|-----|-----|-----|"]
for rel, k, p, b, l, d in rows:
    lines.append(f"| `{rel}` | {k} | {p} | {b} | {l} | {d} |")
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nWrote {out}")
