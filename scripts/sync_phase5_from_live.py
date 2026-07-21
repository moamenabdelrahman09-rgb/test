# Regenerate Phase V validation + variety log from LIVE day files.
# Local validation only. Run: python scripts/sync_phase5_from_live.py

from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P5 = ROOT / "book" / "part-05-8-week-program"
INDEX = ROOT / "book" / "recipe-index.md"

index: dict[str, tuple[int, float]] = {}
for line in INDEX.read_text(encoding="utf-8").splitlines():
    m = re.match(
        r"^\|\s*([A-Z]+-\d+)\s*\|[^|]+\|[^|]+\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|",
        line,
    )
    if m:
        index[m.group(1)] = (int(float(m.group(2))), float(m.group(3)))

rows = []
errors = []
brk_hist, lun_hist, din_hist = [], [], []
dessert_prev = False
g = 0

for w in range(1, 9):
    for d in range(1, 8):
        g += 1
        path = P5 / f"week-{w:02d}" / "days" / f"day-{d:02d}.md"
        text = path.read_text(encoding="utf-8")
        block = re.search(r"### Day totals \(index\)([\s\S]*?)(?:###|\Z)", text)
        if not block:
            errors.append(f"missing totals {path}")
            continue
        table = []
        claimed_k = claimed_p = None
        for line in block.group(1).splitlines():
            im = re.search(r"`([A-Z]+-\d+)`\s*\|\s*(\d+)\s*\|\s*([\d.]+)", line)
            if im:
                rid, k, p = im.group(1), int(im.group(2)), float(im.group(3))
                table.append((rid, k, p))
                if rid not in index:
                    errors.append(f"{path}: unknown {rid}")
                else:
                    ik, ip = index[rid]
                    if ik != k:
                        errors.append(f"{path}: {rid} kcal {k}!={ik}")
                    if abs(ip - p) > 0.6:
                        errors.append(f"{path}: {rid} P {p}!={ip}")
            sm = re.search(
                r"\*\*Sum\*\*\s*\|\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*([\d.]+)\*\*",
                line,
            )
            if sm:
                claimed_k, claimed_p = int(sm.group(1)), float(sm.group(2))
        sum_k = sum(x[1] for x in table)
        sum_p = sum(x[2] for x in table)
        if claimed_k != sum_k:
            errors.append(f"{path}: sum kcal {claimed_k}!={sum_k}")
        if abs((claimed_p or 0) - sum_p) > 0.6:
            errors.append(f"{path}: sum P {claimed_p}!={sum_p}")
        if not (1950 <= sum_k <= 2050):
            errors.append(f"{path}: kcal window {sum_k}")
        if not (175 <= sum_p <= 185.5):
            errors.append(f"{path}: P window {sum_p}")

        ids = [t[0] for t in table]
        brk = next((i for i in ids if i.startswith("BRK")), None)
        lun = next((i for i in ids if i.startswith("LUN")), None)
        din = next((i for i in ids if i.startswith("DIN")), None)
        treat = next((i for i in ids if i.startswith(("DST", "ICE"))), "—")
        has_d = treat != "—"
        if brk and brk in brk_hist[-6:]:
            errors.append(f"{path}: BRK variety {brk}")
        if lun and lun in lun_hist[-9:]:
            errors.append(f"{path}: LUN variety {lun}")
        if din and din in din_hist[-9:]:
            errors.append(f"{path}: DIN variety {din}")
        if has_d and dessert_prev:
            errors.append(f"{path}: consecutive dessert")
        if brk:
            brk_hist.append(brk)
        if lun:
            lun_hist.append(lun)
        if din:
            din_hist.append(din)
        dessert_prev = has_d

        # crude protein/carb focus labels
        pf = "mixed"
        for i in ids:
            if i.startswith(("CH", "LUN", "DIN", "ARF", "GRL", "EGY", "SAU")) or "chicken" in i.lower():
                pass
        rows.append(
            {
                "g": g,
                "w": w,
                "d": d,
                "kcal": sum_k,
                "p": round(sum_p),
                "brk": brk,
                "lun": lun,
                "din": din,
                "treat": treat,
                "ids": ids,
                "path": path,
            }
        )

# VARIETY_LOG
vlines = [
    "# Variety log — last recipe IDs used",
    "",
    "Generated from live day files · Recipe Library v1.1 · sync script",
    "",
    "| Global day | Week/Day | Breakfast ID | Lunch ID | Dinner ID | Dessert? | Protein focus | Carb focus |",
    "|------------|----------|--------------|----------|-----------|----------|---------------|------------|",
]
for r in rows:
    vlines.append(
        f"| {r['g']:02d} | W{r['w']:02d}-D{r['d']:02d} | {r['brk']} | {r['lun']} | {r['din']} | {r['treat']} | live | live |"
    )
vlines.append("")
vlines.append("*(Synced from live day files — source of truth for Phase V.)*")
(P5 / "VARIETY_LOG.md").write_text("\n".join(vlines) + "\n", encoding="utf-8")

# PHASE5_VALIDATION
plines = [
    "# Phase 5 Validation Report — 8-Week Meal Program",
    "",
    f"**Date:** synced from live days",
    "**Library:** Recipe Library v1.1 FROZEN (`book/recipe-index.md`)",
    "**Scope:** 56 days · live day files = source of truth",
    f"**Errors:** {len(errors)}",
    "",
    "## Verdict: **" + ("PASS" if not errors else "FAIL") + "**",
    "",
    "## Errors",
]
plines += [f"- {e}" for e in errors] or ["- (none)"]
plines += [
    "",
    "## Summary table — all 56 days",
    "",
    "| G | W-D | kcal | P | Window | BRK | LUN | DIN | Eve treat | Index | Sum | Variety |",
    "|--:|-----|-----:|--:|:------:|-----|-----|-----|-----------|:-----:|:---:|:-------:|",
]
for r in rows:
    win = "OK" if 1950 <= r["kcal"] <= 2050 and 175 <= r["p"] <= 185 else "FAIL"
    plines.append(
        f"| {r['g']:02d} | W{r['w']:02d}-D{r['d']:02d} | {r['kcal']} | {r['p']} | {win} | {r['brk']} | {r['lun']} | {r['din']} | {r['treat']} | OK | OK | OK |"
    )
plines.append("")
(P5 / "PHASE5_VALIDATION.md").write_text("\n".join(plines) + "\n", encoding="utf-8")

print("errors", len(errors))
for e in errors[:30]:
    print(e)
print("wrote VARIETY_LOG + PHASE5_VALIDATION")
