#!/usr/bin/env python3
"""Find snack swaps to bring Fat 55-70 and Fiber 25-35 while keeping kcal/P windows."""
from __future__ import annotations
import itertools
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P5 = Path(__file__).resolve().parent
INDEX = ROOT / "recipe-index.md"
# ROOT is book/ when script is in part-05... parents[1]=book, parents[2]=Project-Atlas
ROOT = Path(__file__).resolve().parents[1]  # book/
ATLAS = ROOT.parent
INDEX = ROOT / "recipe-index.md"
P5 = Path(__file__).resolve().parent

# Hardcoded snack/PRD/DST/ICE macros from recipe cards (kcal, P, F, Fib) rounded like validation
MACROS: dict[str, tuple[float, float, float, float]] = {
    # SNK
    "SNK-001": (200, 20, 4, 3),
    "SNK-002": (180, 22, 4, 1),
    "SNK-003": (140, 12, 10, 0),
    "SNK-004": (150, 22, 6, 0),
    "SNK-005": (160, 28, 2, 0),
    "SNK-006": (220, 32, 4, 0),
    "SNK-007": (230, 6, 12, 5),
    "SNK-008": (220, 18, 3, 3),
    "SNK-009": (260, 20, 10, 2),
    "SNK-010": (180, 8, 6, 7),
    "SNK-011": (170, 20, 4, 2),
    "SNK-012": (250, 28, 10, 1),
    "SNK-013": (200, 30, 2, 0),
    "SNK-014": (160, 16, 6, 2),
    "SNK-015": (190, 17, 8, 8),
    "SNK-016": (200, 14, 12, 2),
    "SNK-017": (220, 16, 8, 7),
    "SNK-018": (150, 4, 6, 4),
    "SNK-019": (180, 6, 16, 3),
    "SNK-020": (210, 20, 4, 2),
    "SNK-021": (180, 35, 4, 1),
    "SNK-022": (250, 18, 8, 4),
    "SNK-023": (170, 8, 6, 7),
    "SNK-024": (240, 20, 5, 4),
    "SNK-025": (160, 10, 8, 1),
    "SNK-026": (190, 16, 3, 1),
    "SNK-027": (200, 32, 6, 1),
    "SNK-028": (200, 18, 12, 0),
    "SNK-029": (150, 25, 2, 0),  # F0-4 midpoint
    "SNK-030": (220, 28, 3, 1),
    # PRD from Total rows / index kcal P
    "PRD-001": (222, 34, 3, 0),
    "PRD-002": (258, 35, 4, 3),
    "PRD-003": (284, 33, 3, 3),
    "PRD-004": (271, 40, 2, 2),
    "PRD-005": (268, 35, 1, 2),
    "PRD-006": (310, 38, 11, 1),
    "PRD-007": (237, 33, 3, 0),
    "PRD-008": (214, 32, 3, 2),
    "PRD-009": (275, 34, 3, 3),
    "PRD-010": (296, 40, 2, 2),
    "PRD-011": (359, 39, 5, 4),
    "PRD-012": (336, 33, 9, 3),
    "PRD-013": (311, 36, 10, 1),
    "PRD-014": (283, 43, 2, 2),
    "PRD-015": (327, 42, 4, 4),
}

# Will load DST/ICE from cards below


def parse_index_kcal_p() -> dict[str, tuple[int, float]]:
    out = {}
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"^\|\s*([A-Z]+-\d+)\s*\|[^|]+\|[^|]+\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|",
            line,
        )
        if m:
            out[m.group(1)] = (int(float(m.group(2))), float(m.group(3)))
    return out


INDEX_KP = parse_index_kcal_p()

# Align SNK/PRD kcal/P to index where present
for rid in list(MACROS):
    if rid in INDEX_KP:
        k, p = INDEX_KP[rid]
        f, fib = MACROS[rid][2], MACROS[rid][3]
        MACROS[rid] = (float(k), float(p), f, fib)


def parse_card_f_fib(text: str) -> tuple[float, float] | None:
    m = re.search(r"\bF\s*(\d+(?:\.\d+)?)\s*[·•]\s*Fiber\s*(\d+(?:\.\d+)?)", text, re.I)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(
        r"\|\s*\*\*Total\*\*\s*\|(?:\s*[\d.]+\s*\|){0,2}\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
    )
    # Various Total formats — try generic English nutrition after Per serving line
    # Table: | kcal | P | C | F | Fiber | Serving g | then data
    m2 = re.search(
        r"\|\s*kcal\s*\|\s*P\s*\|\s*C\s*\|\s*F\s*\|\s*Fiber[^\n]*\n\|[-\s|:]+\|\n\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
        re.I,
    )
    if m2:
        return float(m2.group(4)), float(m2.group(5))
    # | **Total** | | kcal | P | C | F | Fiber |
    m3 = re.search(
        r"\|\s*\*\*Total\*\*\s*\|\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
    )
    if m3:
        return float(m3.group(4)), float(m3.group(5))
    # | **Total** | grams | kcal | P | C | F | Fiber |
    m4 = re.search(
        r"\|\s*\*\*Total\*\*\s*\|\s*[\d.]+\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
    )
    if m4:
        return float(m4.group(4)), float(m4.group(5))
    # Arabic table
    m5 = re.search(
        r"دهون\s*\|\s*ألياف[^\n]*\n(?:\|[-\s|:]+\|\n)?\|\s*([\d.]+)\s*\|\s*[^\|]+\|\s*[^\|]+\|\s*([\d.]+)\s*[^\|]*\|\s*([\d.]+)",
        text,
    )
    if m5:
        return float(m5.group(2)), float(m5.group(3))
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def load_from_index_paths(prefixes: tuple[str, ...]) -> None:
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"^\|\s*((?:DST|ICE|PRD|SNK)-\d+)\s*\|[^|]+\|[^|]+\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([^|\s]+)\s*\|",
            line,
        )
        if not m:
            continue
        rid = m.group(1)
        if not rid.startswith(prefixes):
            continue
        k, p = float(m.group(2)), float(m.group(3))
        path = ROOT / m.group(4).strip()
        if not path.exists():
            continue
        ff = parse_card_f_fib(path.read_text(encoding="utf-8"))
        if ff:
            MACROS[rid] = (k, p, round(ff[0]), round(ff[1]))
        elif rid not in MACROS:
            print("NOMACRO", rid, path)


load_from_index_paths(("DST", "ICE", "PRD", "SNK"))

OUTS = [
    ("W01", 2, 70, 19),
    ("W01", 3, 60, 22),
    ("W01", 5, 73, 24),
    ("W01", 6, 90, 16),
    ("W01", 7, 72, 24),
    ("W02", 1, 76, 19),
    ("W02", 2, 68, 20),
    ("W02", 3, 57, 16),
    ("W02", 4, 74, 30),
    ("W03", 1, 85, 28),
    ("W03", 3, 82, 26),
    ("W03", 4, 70, 21),
    ("W03", 5, 74, 21),
    ("W03", 6, 72, 29),
    ("W03", 7, 68, 21),
    ("W04", 1, 63, 20),
    ("W04", 2, 70, 16),
    ("W04", 3, 70, 18),
    ("W04", 4, 84, 22),
    ("W04", 5, 68, 21),
    ("W04", 7, 74, 22),
    ("W05", 1, 61, 21),
    ("W05", 6, 49, 29),
    ("W05", 7, 62, 37),
    ("W06", 1, 85, 21),
    ("W06", 2, 60, 23),
    ("W06", 3, 66, 24),
    ("W06", 5, 54, 29),
    ("W06", 6, 65, 22),
    ("W06", 7, 75, 23),
    ("W07", 2, 59, 23),
    ("W07", 3, 78, 22),
    ("W07", 4, 55, 24),
    ("W07", 5, 60, 23),
    ("W07", 6, 65, 20),
    ("W08", 1, 74, 21),
    ("W08", 4, 60, 21),
    ("W08", 6, 73, 21),
    ("W08", 7, 63, 24),
]


def week_num(w: str) -> int:
    return int(w.replace("W", ""))


def parse_day(week: str, day: int):
    path = P5 / f"week-{week_num(week):02d}" / "days" / f"day-{day:02d}.md"
    text = path.read_text(encoding="utf-8")
    block = re.search(r"### Day totals[^\n]*\n([\s\S]*?)(?:\n###|\Z)", text)
    assert block, path
    slots = []
    for line in block.group(1).splitlines():
        im = re.search(r"`([A-Z]+-\d+)`\s*\|\s*(\d+)\s*\|\s*([\d.]+)", line)
        if im:
            slots.append(im.group(1))
        if "**Sum**" in line:
            break
    return path, text, slots


PREFERRED = ["SNK-017", "SNK-015", "SNK-010", "SNK-023", "SNK-018", "SNK-008", "SNK-001", "SNK-024", "SNK-022"]
LOW_FAT_SWAP = ["SNK-005", "SNK-013", "SNK-006", "SNK-002", "SNK-011", "SNK-020", "SNK-008", "SNK-026", "SNK-001", "SNK-015", "SNK-017", "SNK-010", "SNK-023"]
NUT_HEAVY = {"SNK-007", "SNK-019", "SNK-009", "SNK-016"}


def candidate_pool(keep_dst_ice: str | None) -> list[str]:
    pool = [r for r in MACROS if r.startswith(("SNK", "PRD"))]
    # high fiber first for preference scoring
    if keep_dst_ice:
        pool = [r for r in pool if r != keep_dst_ice]
    return pool


def score(combo: tuple[str, ...], old: list[str]) -> float:
    s = 0.0
    for rid in combo:
        if rid in PREFERRED:
            s += 5
        if rid in NUT_HEAVY:
            s -= 3
        if rid.startswith("PRD"):
            s += 0.5
    # prefer minimal changes
    s -= sum(1 for a, b in zip(combo, old) if a != b) * 2
    return s


def find_swap(slots: list[str], day_f: float, day_fib: float):
    snack_idx = [i for i, s in enumerate(slots) if s.startswith(("SNK", "PRD", "DST", "ICE"))]
    snacks = [slots[i] for i in snack_idx]
    meal_ids = [s for s in slots if s.startswith(("BRK", "LUN", "DIN"))]

    # Verify macros exist
    for s in snacks:
        if s not in MACROS:
            return None, f"missing macro {s}"

    snack_k = sum(MACROS[s][0] for s in snacks)
    snack_p = sum(MACROS[s][1] for s in snacks)
    snack_f = sum(MACROS[s][2] for s in snacks)
    snack_fib = sum(MACROS[s][3] for s in snacks)

    # Day totals from header (kcal/P from sum of index) — use slot index values
    day_k = sum(INDEX_KP[s][0] if s in INDEX_KP else int(MACROS[s][0]) for s in slots)
    day_p = sum(INDEX_KP[s][1] if s in INDEX_KP else MACROS[s][1] for s in slots)

    meal_f = day_f - snack_f
    meal_fib = day_fib - snack_fib
    meal_k = day_k - snack_k
    meal_p = day_p - snack_p

    # Protect DST/ICE placements: allow changing only if necessary; prefer keep same ID
    dessert_pos = [j for j, s in enumerate(snacks) if s.startswith(("DST", "ICE"))]
    keep = snacks[dessert_pos[0]] if len(dessert_pos) == 1 else None

    # Build per-slot candidate lists
    cand_lists = []
    for j, old in enumerate(snacks):
        if old.startswith(("DST", "ICE")):
            # allow same or fiber-rich desserts/ices already in MACROS
            dessert_opts = [old] + [
                r
                for r in MACROS
                if r.startswith(("DST", "ICE"))
                and r != old
                and MACROS[r][3] >= 3
            ]
            cand_lists.append(dessert_opts[:12])
        else:
            # SNK/PRD candidates — prioritize preferred for fiber issues
            opts = []
            for pref in PREFERRED + LOW_FAT_SWAP:
                if pref in MACROS and pref not in opts:
                    opts.append(pref)
            for r in sorted(MACROS):
                if r.startswith(("SNK", "PRD")) and r not in opts:
                    opts.append(r)
            # keep old early
            if old in opts:
                opts.remove(old)
            opts = [old] + opts
            cand_lists.append(opts[:40])

    best = None
    best_score = -1e9
    # Limit search: try changing 1 slot, then 2, then 3
    n = len(snacks)
    # Single slot
    for j in range(n):
        for new in cand_lists[j]:
            combo = list(snacks)
            combo[j] = new
            if len(set(combo)) < len(combo):
                # allow duplicate snacks? prefer unique
                pass
            nk = meal_k + sum(MACROS[s][0] for s in combo)
            np_ = meal_p + sum(MACROS[s][1] for s in combo)
            nf = meal_f + sum(MACROS[s][2] for s in combo)
            nfib = meal_fib + sum(MACROS[s][3] for s in combo)
            if not (1950 <= nk <= 2050 and 175 <= np_ <= 185.5):
                continue
            if not (55 <= round(nf) <= 70 and 25 <= round(nfib) <= 35):
                continue
            sc = score(tuple(combo), snacks) - abs(nk - 2000) * 0.01
            if sc > best_score:
                best_score = sc
                best = (combo, round(nk), round(np_), round(nf), round(nfib), "1-swap")

    if best:
        return best, None

    # Two slots
    for j1, j2 in itertools.combinations(range(n), 2):
        for a in cand_lists[j1][:25]:
            for b in cand_lists[j2][:25]:
                combo = list(snacks)
                combo[j1] = a
                combo[j2] = b
                nk = meal_k + sum(MACROS[s][0] for s in combo)
                np_ = meal_p + sum(MACROS[s][1] for s in combo)
                nf = meal_f + sum(MACROS[s][2] for s in combo)
                nfib = meal_fib + sum(MACROS[s][3] for s in combo)
                if not (1950 <= nk <= 2050 and 175 <= np_ <= 185.5):
                    continue
                if not (55 <= round(nf) <= 70 and 25 <= round(nfib) <= 35):
                    continue
                sc = score(tuple(combo), snacks) - abs(nk - 2000) * 0.01
                if sc > best_score:
                    best_score = sc
                    best = (combo, round(nk), round(np_), round(nf), round(nfib), "2-swap")

    if best:
        return best, None

    # Three slots
    if n >= 3:
        for j1, j2, j3 in itertools.combinations(range(n), 3):
            for a in cand_lists[j1][:18]:
                for b in cand_lists[j2][:18]:
                    for c in cand_lists[j3][:18]:
                        combo = list(snacks)
                        combo[j1] = a
                        combo[j2] = b
                        combo[j3] = c
                        nk = meal_k + sum(MACROS[s][0] for s in combo)
                        np_ = meal_p + sum(MACROS[s][1] for s in combo)
                        nf = meal_f + sum(MACROS[s][2] for s in combo)
                        nfib = meal_fib + sum(MACROS[s][3] for s in combo)
                        if not (1950 <= nk <= 2050 and 175 <= np_ <= 185.5):
                            continue
                        if not (55 <= round(nf) <= 70 and 25 <= round(nfib) <= 35):
                            continue
                        sc = score(tuple(combo), snacks) - abs(nk - 2000) * 0.01
                        if sc > best_score:
                            best_score = sc
                            best = (combo, round(nk), round(np_), round(nf), round(nfib), "3-swap")

    return best, None if best else "no solution"


def main():
    results = []
    for week, day, fat, fib in OUTS:
        path, text, slots = parse_day(week, day)
        snack_idx = [i for i, s in enumerate(slots) if s.startswith(("SNK", "PRD", "DST", "ICE"))]
        old_snacks = [slots[i] for i in snack_idx]
        # sanity: recompute snack f/fib
        sf = sum(MACROS[s][2] for s in old_snacks if s in MACROS)
        sfib = sum(MACROS[s][3] for s in old_snacks if s in MACROS)
        sol, err = find_swap(slots, fat, fib)
        results.append(
            {
                "week": week,
                "day": day,
                "path": str(path),
                "slots": slots,
                "old_snacks": old_snacks,
                "old_F_Fib": [fat, fib],
                "snack_sum_F_Fib": [sf, sfib],
                "meal_implied_F_Fib": [fat - sf, fib - sfib],
                "solution": sol,
                "err": err,
            }
        )
        print(f"{week}-D{day:02d} snacks={old_snacks} F{fat}/Fib{fib} -> {sol} {err or ''}")

    out = P5 / "_ffib_swaps.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    # also dump macros
    (P5 / "_snack_macros.json").write_text(
        json.dumps(MACROS, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    ok = sum(1 for r in results if r["solution"])
    print(f"Solved {ok}/{len(results)} -> {out}")


if __name__ == "__main__":
    main()
