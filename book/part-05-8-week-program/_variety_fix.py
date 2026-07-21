#!/usr/bin/env python3
"""Fix variety-window collisions after F/Fib meal swaps."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # book/
P5 = Path(__file__).resolve().parent
INDEX = ROOT / "recipe-index.md"

# Snack/PRD macros (kcal, P, F, Fib) — align kcal/P to index
MACROS: dict[str, tuple[float, float, float, float]] = {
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
    "SNK-029": (150, 25, 2, 0),
    "SNK-030": (220, 28, 3, 1),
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


def parse_index() -> tuple[dict[str, tuple[int, float]], dict[str, str]]:
    kp, paths = {}, {}
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        m = re.match(
            r"^\|\s*([A-Z]+-\d+)\s*\|[^|]+\|[^|]+\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([^|\s]+)\s*\|",
            line,
        )
        if m:
            kp[m.group(1)] = (int(float(m.group(2))), float(m.group(3)))
            paths[m.group(1)] = m.group(4).strip()
    return kp, paths


INDEX_KP, INDEX_PATH = parse_index()

for rid in list(MACROS):
    if rid in INDEX_KP:
        k, p = INDEX_KP[rid]
        f, fib = MACROS[rid][2], MACROS[rid][3]
        MACROS[rid] = (float(k), float(p), f, fib)


def parse_card_f_fib(text: str) -> tuple[float, float] | None:
    m = re.search(r"\bF\s*(\d+(?:\.\d+)?)\s*[·•]\s*Fiber\s*(\d+(?:\.\d+)?)", text, re.I)
    if m:
        return float(m.group(1)), float(m.group(2))
    m2 = re.search(
        r"\|\s*kcal\s*\|\s*P\s*\|\s*C\s*\|\s*F\s*\|\s*Fiber[^\n]*\n\|[-\s|:]+\|\n\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
        re.I,
    )
    if m2:
        return float(m2.group(4)), float(m2.group(5))
    m3 = re.search(
        r"\|\s*\*\*Total\*\*\s*\|\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
    )
    if m3:
        return float(m3.group(4)), float(m3.group(5))
    m4 = re.search(
        r"\|\s*\*\*Total\*\*\s*\|\s*[\d.]+\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
    )
    if m4:
        return float(m4.group(4)), float(m4.group(5))
    for pat in [
        r"دهون[:\s]*(\d+(?:\.\d+)?).*?ألياف[:\s]*(\d+(?:\.\d+)?)",
        r"F[:\s]*(\d+(?:\.\d+)?).*?(?:Fiber|ألياف)[:\s]*(\d+(?:\.\d+)?)",
    ]:
        mm = re.search(pat, text, re.I | re.S)
        if mm:
            return float(mm.group(1)), float(mm.group(2))
    return None


def load_meal_macros() -> list[str]:
    missing = []
    for rid, rel in INDEX_PATH.items():
        if not rid.startswith(("BRK", "LUN", "DIN", "DST", "ICE")):
            continue
        path = ROOT / rel
        if not path.exists():
            missing.append(rid)
            continue
        ff = parse_card_f_fib(path.read_text(encoding="utf-8"))
        if ff and rid in INDEX_KP:
            k, p = INDEX_KP[rid]
            MACROS[rid] = (float(k), float(p), round(ff[0]), round(ff[1]))
        else:
            missing.append(rid)
    return missing


def day_path(gday: int) -> Path:
    week = (gday - 1) // 7 + 1
    day = (gday - 1) % 7 + 1
    return P5 / f"week-{week:02d}" / "days" / f"day-{day:02d}.md"


def parse_day_slots(text: str) -> list[str]:
    block = re.search(r"### Day totals[^\n]*\n([\s\S]*?)(?:\n###|\Z)", text)
    assert block
    slots = []
    for line in block.group(1).splitlines():
        im = re.search(r"`([A-Z]+-\d+)`\s*\|\s*(\d+)\s*\|\s*([\d.]+)", line)
        if im:
            slots.append(im.group(1))
        if "**Sum**" in line:
            break
    return slots


def parse_header_ff(text: str) -> tuple[int, int]:
    # Arabic table: سعرات | بروتين | كارب | دهون | ألياف
    m = re.search(
        r"\|[^\n]*سعرات[^\n]*\n\|[-\s|:]+\|\n\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
        text,
    )
    if m:
        return int(round(float(m.group(4)))), int(round(float(m.group(5))))
    raise ValueError("no header F/Fib")


def wd_label(gday: int) -> str:
    week = (gday - 1) // 7 + 1
    day = (gday - 1) % 7 + 1
    return f"W{week:02d}-D{day:02d}"


def load_schedule() -> list[dict]:
    days = []
    for g in range(1, 57):
        path = day_path(g)
        text = path.read_text(encoding="utf-8")
        slots = parse_day_slots(text)
        f, fib = parse_header_ff(text)
        brk = next(s for s in slots if s.startswith("BRK"))
        lun = next(s for s in slots if s.startswith("LUN"))
        din = next(s for s in slots if s.startswith("DIN"))
        desserts = [s for s in slots if s.startswith(("DST", "ICE"))]
        snacks = [s for s in slots if s.startswith(("SNK", "PRD", "DST", "ICE"))]
        days.append(
            {
                "g": g,
                "wd": wd_label(g),
                "path": path,
                "slots": slots,
                "brk": brk,
                "lun": lun,
                "din": din,
                "desserts": desserts,
                "snacks": snacks,
                "F": f,
                "Fib": fib,
            }
        )
    return days


WINDOWS = {"BRK": 6, "LUN": 9, "DIN": 9}  # previous N days


def is_ok(sched: list[dict], g: int, slot: str, rid: str, ignore_self: bool = True) -> bool:
    """slot is BRK/LUN/DIN; g is 1-based global day."""
    win = WINDOWS[slot]
    key = slot.lower()
    for d in sched:
        if d["g"] == g and ignore_self:
            continue
        if abs(d["g"] - g) <= win and d["g"] != g:
            if d[key] == rid:
                return False
        # also check same day only once
    # check previous+future within window
    for other in sched:
        if other["g"] == g:
            continue
        if abs(other["g"] - g) <= win and other[key] == rid:
            return False
    return True


def variety_violations(sched: list[dict]) -> list[str]:
    outs = []
    for d in sched:
        g = d["g"]
        for slot, key, win in [
            ("BRK", "brk", 6),
            ("LUN", "lun", 9),
            ("DIN", "din", 9),
        ]:
            rid = d[key]
            for other in sched:
                if other["g"] >= g:
                    continue
                if g - other["g"] <= win and other[key] == rid:
                    outs.append(
                        f"{d['wd']}({g}) {slot}-{rid} vs {other['wd']}({other['g']}) gap={g-other['g']}"
                    )
        # DST/ICE consecutive
        if d["desserts"]:
            prev = next((x for x in sched if x["g"] == g - 1), None)
            if prev and prev["desserts"]:
                outs.append(
                    f"{d['wd']}({g}) dessert consecutive with {prev['wd']}: {d['desserts']} / {prev['desserts']}"
                )
    return outs


def kp(rid: str) -> tuple[float, float]:
    if rid in INDEX_KP:
        return float(INDEX_KP[rid][0]), float(INDEX_KP[rid][1])
    return MACROS[rid][0], MACROS[rid][1]


def ff(rid: str) -> tuple[float, float]:
    return MACROS[rid][2], MACROS[rid][3]


def day_totals(slots: list[str]) -> tuple[int, int, int, int]:
    k = sum(kp(s)[0] for s in slots)
    p = sum(kp(s)[1] for s in slots)
    f = sum(ff(s)[0] for s in slots)
    fib = sum(ff(s)[1] for s in slots)
    return int(round(k)), int(round(p)), int(round(f)), int(round(fib))


def residual_day_ff(slots: list[str], old_slots: list[str], old_f: float, old_fib: float) -> tuple[int, int]:
    """Recompute header F/Fib using residual method when meal F/Fib changes."""
    # old_meal_ff = old_header - old_snack_ff; new = old_meal_ff + new_snack + meal deltas via cards
    # Cleaner: if all slot macros known, sum them. Else residual on changed slots only.
    old_known = all(s in MACROS for s in old_slots)
    new_known = all(s in MACROS for s in slots)
    if old_known and new_known:
        # Adjust relative to old header using card deltas (keeps residual alignment with prior day)
        old_sum_f = sum(ff(s)[0] for s in old_slots)
        old_sum_fib = sum(ff(s)[1] for s in old_slots)
        new_sum_f = sum(ff(s)[0] for s in slots)
        new_sum_fib = sum(ff(s)[1] for s in slots)
        # Prefer absolute card sum if close to old header; else delta from old header
        abs_f, abs_fib = int(round(new_sum_f)), int(round(new_sum_fib))
        # residual-preserving: old_header + (new_card_sum - old_card_sum)
        res_f = int(round(old_f + (new_sum_f - old_sum_f)))
        res_fib = int(round(old_fib + (new_sum_fib - old_sum_fib)))
        return res_f, res_fib
    # Fallback: absolute
    return day_totals(slots)[2], day_totals(slots)[3]


def candidates(prefix: str) -> list[str]:
    return sorted(
        [r for r in INDEX_KP if r.startswith(prefix + "-") and r in MACROS],
        key=lambda r: (ff(r)[0], -ff(r)[1], r),
    )


def find_replacement(
    sched: list[dict],
    g: int,
    slot: str,
    prefer_lower_fat_than: float | None,
    old_rid: str,
) -> list[tuple[str, float, float, float, float]]:
    """Return ranked candidate list of (id, kcal, P, F, Fib)."""
    out = []
    for rid in candidates(slot):
        if rid == old_rid:
            continue
        if not is_ok(sched, g, slot, rid):
            continue
        k, p = kp(rid)
        f, fib = ff(rid)
        if prefer_lower_fat_than is not None and f > prefer_lower_fat_than + 0.5:
            continue
        out.append((rid, k, p, f, fib))
    return out


def try_meal_swap(
    sched: list[dict],
    g: int,
    changes: dict[str, str],
    need_fat_cut: bool,
) -> dict | None:
    """Try applying meal ID changes; optionally adjust snacks to keep windows.
    changes: {'LUN': 'LUN-025', ...}
    """
    d = sched[g - 1]
    old_slots = list(d["slots"])
    new_slots = list(old_slots)
    meal_map = {"BRK": 0, "LUN": 0, "DIN": 0}
    for i, s in enumerate(new_slots):
        if s.startswith("BRK"):
            meal_map["BRK"] = i
        elif s.startswith("LUN"):
            meal_map["LUN"] = i
        elif s.startswith("DIN"):
            meal_map["DIN"] = i

    for slot, new_id in changes.items():
        if not is_ok(sched, g, slot, new_id):
            return None
        if new_id not in MACROS or new_id not in INDEX_KP:
            return None
        new_slots[meal_map[slot]] = new_id

    # Test kcal/P with current snacks
    k, p, _, _ = day_totals(new_slots)
    f, fib = residual_day_ff(new_slots, old_slots, d["F"], d["Fib"])

    def ok_win(kk, pp, ff_, fib_):
        return 1950 <= kk <= 2050 and 175 <= pp <= 185.5 and 55 <= ff_ <= 70 and 25 <= fib_ <= 35

    if ok_win(k, p, f, fib):
        return {"slots": new_slots, "kcal": k, "P": int(round(p)), "F": f, "Fib": fib, "snack_changed": False}

    # Try snack adjustments (prefer high-fiber already used)
    snack_idx = [i for i, s in enumerate(new_slots) if s.startswith(("SNK", "PRD"))]
    prefer = ["SNK-017", "SNK-015", "SNK-010", "SNK-023", "SNK-018", "SNK-022", "SNK-008", "SNK-012", "SNK-013", "SNK-001", "PRD-011", "PRD-002"]
    # single snack swap
    for j in snack_idx:
        old = new_slots[j]
        opts = [old] + [x for x in prefer if x in MACROS and x != old]
        for cand in opts[1:]:
            trial = list(new_slots)
            trial[j] = cand
            # avoid duplicate snacks ideally
            kk, pp, _, _ = day_totals(trial)
            ff_, fib_ = residual_day_ff(trial, old_slots, d["F"], d["Fib"])
            if ok_win(kk, pp, ff_, fib_):
                return {"slots": trial, "kcal": kk, "P": int(round(pp)), "F": ff_, "Fib": fib_, "snack_changed": True}

    # two snack swaps
    for a in range(len(snack_idx)):
        for b in range(a + 1, len(snack_idx)):
            i1, i2 = snack_idx[a], snack_idx[b]
            for c1 in prefer:
                for c2 in prefer:
                    if c1 == c2:
                        continue
                    trial = list(new_slots)
                    trial[i1] = c1
                    trial[i2] = c2
                    kk, pp, _, _ = day_totals(trial)
                    ff_, fib_ = residual_day_ff(trial, old_slots, d["F"], d["Fib"])
                    if ok_win(kk, pp, ff_, fib_):
                        return {"slots": trial, "kcal": kk, "P": int(round(pp)), "F": ff_, "Fib": fib_, "snack_changed": True}
    return None


def apply_to_day_file(path: Path, new_slots: list[str], kcal: int, P: int, F: int, Fib: int) -> None:
    text = path.read_text(encoding="utf-8")
    old_slots = parse_day_slots(text)

    # Update header macros table
    def repl_header(m):
        # keep carb from approximate or leave; recompute C roughly
        # C = (kcal - 4*P - 9*F)/4
        c = max(0, int(round((kcal - 4 * P - 9 * F) / 4)))
        return f"| {kcal} | {P} | {c} | {F} | {Fib} | ٣+ لتر |"

    text2, n = re.subn(
        r"\|\s*\d+\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*٣\+ لتر\s*\|",
        repl_header,
        text,
        count=1,
    )
    if n == 0:
        raise ValueError(f"header replace failed {path}")

    # Update تحقق الفهرس lines
    text2 = re.sub(
        r"(\*\*تحقق الفهرس:\*\*[^\n]*K\s*=\s*)\d+(\s*·\s*P\s*=\s*)\d+",
        rf"\g<1>{kcal}\g<2>{P}",
        text2,
    )
    text2 = re.sub(
        r"(\*\*تحقق الفهرس:\*\*\s*)\d+(\s*=\s*sum kcal\s*·\s*)\d+(\s*=\s*sum protein)",
        rf"\g<1>{kcal}\g<2>{P}\g<3>",
        text2,
    )

    # Map old->new for section headers and totals
    # Build section ID updates by slot position order in day totals (same order as sections usually)
    labels = [
        ("Breakfast", "الإفطار", "إفطار"),
        ("Snack AM", "سناك صباحي", None),
        ("Lunch", "الغداء", "غداء"),
        ("Snack PM", "سناك بعد الظهر", None),
        ("Dinner", "العشاء", "عشاء"),
        ("Snack Eve", "سناك مسائي", None),
    ]

    for old, new in zip(old_slots, new_slots):
        if old == new:
            continue
        ok_, op = kp(old)
        nk, np_ = kp(new)
        # Replace section headers that mention the old ID when unique in sections
        # Pattern: `OLD` (kcal ...
        # Only replace first occurrence in meal sections for this ID if it appears as primary
        # Safer: replace all `OLD` primary slot mentions carefully

    # Rebuild Day totals block
    def fmt_row(label: str, rid: str) -> str:
        k, p = kp(rid)
        return f"| {label} | `{rid}` | {int(k)} | {int(p) if p == int(p) else p} |"

    # Detect label language from existing totals
    arabic = "إفطار" in text or "غداء" in text
    if arabic:
        row_labels = ["إفطار", "سناك صباحي", "غداء", "سناك بعد الظهر", "عشاء", "سناك مسائي"]
    else:
        row_labels = ["Breakfast", "Snack AM", "Lunch", "Snack PM", "Dinner", "Snack Eve"]

    new_block_lines = [
        "### Day totals (index)",
        "| Slot | ID | kcal | P |",
        "|------|-----|-----:|--:|",
    ]
    for lab, rid in zip(row_labels, new_slots):
        k, p = kp(rid)
        new_block_lines.append(f"| {lab} | `{rid}` | {int(k)} | {int(p) if float(p)==int(p) else p} |")
    new_block_lines.append(f"| **Sum** | | **{kcal}** | **{P}** |")
    new_block = "\n".join(new_block_lines)

    text2 = re.sub(
        r"### Day totals[^\n]*\n[\s\S]*?(?=\n### |\Z)",
        new_block + "\n",
        text2,
        count=1,
    )

    # Update section meal IDs and kcal/P displays
    # Find numbered sections 1-6
    section_patterns = [
        (r"(## 1\. [^\n—]*—\s*`)([A-Z]+-\d+)(`\s*\()([^)]+)(\))", 0),
        (r"(## 2\. [^\n—]*—\s*`)([A-Z]+-\d+)(`\s*\()([^)]+)(\))", 1),
        (r"(## 3\. [^\n—]*—\s*`)([A-Z]+-\d+)(`\s*\()([^)]+)(\))", 2),
        (r"(## 4\. [^\n—]*—\s*`)([A-Z]+-\d+)(`\s*\()([^)]+)(\))", 3),
        (r"(## 5\. [^\n—]*—\s*`)([A-Z]+-\d+)(`\s*\()([^)]+)(\))", 4),
        (r"(## 6\. [^\n—]*—\s*`)([A-Z]+-\d+)(`\s*\()([^)]+)(\))", 5),
    ]

    def make_repl(idx):
        rid = new_slots[idx]
        k, p = kp(rid)
        # preserve style: with or without "kcal" / "g P"
        def _repl(m):
            old_paren = m.group(4)
            if "kcal" in old_paren or "g P" in old_paren:
                paren = f"{int(k)} kcal / {int(p) if float(p)==int(p) else p} g P"
            else:
                paren = f"{int(k)} / {int(p) if float(p)==int(p) else p}"
            return f"{m.group(1)}{rid}{m.group(3)}{paren}{m.group(5)}"

        return _repl

    for pat, idx in section_patterns:
        text2 = re.sub(pat, make_repl(idx), text2, count=1)

    path.write_text(text2, encoding="utf-8")


def main_analyze():
    missing = load_meal_macros()
    print("MISSING_MACROS", len(missing))
    print("sample", missing[:30])
    for rid in [
        "LUN-016",
        "LUN-025",
        "LUN-022",
        "LUN-029",
        "LUN-017",
        "LUN-021",
        "LUN-035",
        "BRK-007",
        "BRK-016",
        "BRK-004",
        "DIN-010",
        "DIN-028",
        "DIN-011",
        "DIN-032",
        "DIN-015",
        "DIN-014",
        "DIN-025",
    ]:
        print(rid, MACROS.get(rid), INDEX_KP.get(rid))

    sched = load_schedule()
    print("\n=== VIOLATIONS ===")
    for v in variety_violations(sched):
        print(v)

    # Target replacements
    targets = {
        # gday: list of slots to replace (must change away from collision IDs)
        17: ["LUN"],  # W03-D03
        25: ["BRK", "LUN"],  # W04-D04
        28: ["LUN"],  # W04-D07
        42: ["LUN"],  # W06-D07
        45: ["LUN", "DIN"],  # W07-D03
    }

    # Original meals before ffib swap for fat reference
    originals = {
        17: {"LUN": "LUN-025", "DIN": "DIN-011"},
        25: {"BRK": "BRK-016", "LUN": "LUN-022"},
        28: {"LUN": "LUN-029"},
        42: {"LUN": "LUN-029"},
        45: {"LUN": "LUN-017", "DIN": "DIN-028"},
    }

    print("\n=== SEARCH REPLACEMENTS ===")
    proposals = {}
    # Work in order; update sched hypothetically as we go
    working = [dict(x, slots=list(x["slots"])) for x in sched]
    for g, slots_to_fix in targets.items():
        d = working[g - 1]
        print(f"\n--- {d['wd']} current BRK={d['brk']} LUN={d['lun']} DIN={d['din']} F={d['F']} Fib={d['Fib']} ---")
        changes = {}
        for slot in slots_to_fix:
            old = d[slot.lower()]
            orig = originals[g].get(slot, old)
            orig_f = ff(orig)[0] if orig in MACROS else None
            cur_f = ff(old)[0] if old in MACROS else None
            # Prefer similar/lower fat than original if day needed meal fat cut
            prefer_max = None
            if orig_f is not None and cur_f is not None and cur_f < orig_f:
                prefer_max = cur_f + 2  # around the low-fat level we achieved
            elif orig_f is not None:
                prefer_max = orig_f  # don't go higher than original
            cands = find_replacement(working, g, slot, prefer_max, old)
            # If none with fat constraint, relax
            if not cands:
                cands = find_replacement(working, g, slot, None, old)
            print(f"  {slot} replace {old} (orig {orig} F={orig_f}) top cands:")
            for c in cands[:12]:
                print(f"    {c}")
            if not cands:
                print("  NO CANDIDATES")
                continue
            # Try candidates until day windows OK
            found = None
            for cand in cands[:40]:
                trial_changes = dict(changes)
                trial_changes[slot] = cand[0]
                # need all slots in slots_to_fix eventually — for multi, try partial then fill
                if len(trial_changes) < len(slots_to_fix):
                    # just record best fat-similar for now; resolve jointly below
                    pass
                res = try_meal_swap(working, g, trial_changes, need_fat_cut=True)
                if res and len(trial_changes) == len(slots_to_fix):
                    found = (trial_changes, res, cand)
                    break
            if found is None and len(slots_to_fix) > 1:
                # joint search
                lists = {}
                for slot in slots_to_fix:
                    old = d[slot.lower()]
                    orig = originals[g].get(slot, old)
                    orig_f = ff(orig)[0] if orig in MACROS else None
                    cur_f = ff(old)[0] if old in MACROS else None
                    prefer_max = None
                    if orig_f is not None and cur_f is not None and cur_f < orig_f:
                        prefer_max = cur_f + 2
                    cands = find_replacement(working, g, slot, prefer_max, old) or find_replacement(
                        working, g, slot, None, old
                    )
                    lists[slot] = [c[0] for c in cands[:25]]
                keys = list(slots_to_fix)
                from itertools import product

                for combo in product(*[lists[k] for k in keys]):
                    ch = dict(zip(keys, combo))
                    res = try_meal_swap(working, g, ch, need_fat_cut=True)
                    if res:
                        found = (ch, res, None)
                        break
            if found:
                ch, res, _ = found
                print(f"  CHOSEN {ch} -> kcal={res['kcal']} P={res['P']} F={res['F']} Fib={res['Fib']} snacks_changed={res['snack_changed']}")
                print(f"  slots {res['slots']}")
                proposals[g] = (ch, res)
                # update working schedule
                ns = res["slots"]
                working[g - 1]["slots"] = ns
                working[g - 1]["brk"] = next(s for s in ns if s.startswith("BRK"))
                working[g - 1]["lun"] = next(s for s in ns if s.startswith("LUN"))
                working[g - 1]["din"] = next(s for s in ns if s.startswith("DIN"))
                working[g - 1]["F"] = res["F"]
                working[g - 1]["Fib"] = res["Fib"]
                working[g - 1]["snacks"] = [s for s in ns if s.startswith(("SNK", "PRD", "DST", "ICE"))]
                working[g - 1]["desserts"] = [s for s in ns if s.startswith(("DST", "ICE"))]
            else:
                print("  FAILED TO FIND")

    print("\n=== POST VIOLATIONS ===")
    for v in variety_violations(working):
        print(v)

    out_path = P5 / "_variety_proposals.json"
    serial = {}
    for g, (ch, res) in proposals.items():
        serial[str(g)] = {"wd": wd_label(g), "changes": ch, **{k: res[k] for k in res if k != "slots"}, "slots": res["slots"]}
    out_path.write_text(json.dumps(serial, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main_analyze()
