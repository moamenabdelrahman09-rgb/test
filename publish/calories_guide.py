# -*- coding: utf-8 -*-
"""Practical Calories Guide from frozen MASTER dictionary (presentation only)."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "dictionary" / "MASTER.md"
BOOK = ROOT / "book"

# Everyday staples always kept even if unused in a given recipe snapshot
CORE_IDS = {
    "CH001",
    "TK001",
    "FH001",
    "FH003",
    "SH001",
    "EG001",
    "EG002",
    "EG003",
    "DY001",
    "DY003",
    "DY004",
    "LG001",
    "LG002",
    "RI001",
    "RI005",
    "RI010",
    "PO001",
    "PO002",
    "VG001",
    "VG002",
    "VG004",
    "VG005",
    "VG006",
    "VG008",
    "VG009",
    "VG010",
    "FR001",
    "FR002",
    "FR004",
    "NT001",
    "NT002",
    "SD001",
    "OL001",
    "SA005",
    "SP001",
    "SP002",
    "WH001",
    "WT001",
    "LG008",
    "RI013",
    "VG024",
}

# Skip rare spices / lab-only items from the daily guide
SKIP_PREFIX = set()
SKIP_IDS = {
    "BW001",
    "BW002",
    "IC001",
    "SP006",
    "SP007",
    "SP008",
    "SP009",
    "SP010",
    "SP011",
    "SP012",
    "SA007",
    "SA008",
    "SA009",
    "EG004",
    "RI012",
    "RI014",
    "RI015",
    "TO001",
    "LG007",
    "DY012",
    "FH005",
    "VG017",
    "VG030",
    "VG031",
    "VG032",
    "FR008",
    "FR009",
    "FR010",
}

GROUPS = [
    ("بروتين", ("CH", "TK", "BF", "FH", "SH", "EG", "TO")),
    ("ألبان", ("DY",)),
    ("بقوليات", ("LG",)),
    ("كربوهيدرات", ("RI", "PO")),
    ("خضار", ("VG",)),
    ("فواكه", ("FR",)),
    ("مكسرات وبذور ودهون", ("NT", "SD", "OL")),
    ("صلصات وتوابل ومشروبات", ("SA", "SP", "WH", "CO", "WT")),
]


@lru_cache(maxsize=1)
def master_rows() -> list[dict]:
    rows: list[dict] = []
    if not MASTER.is_file():
        return rows
    for ln in MASTER.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 9:
            continue
        iid = cells[0]
        if not re.match(r"^[A-Z]{2}\d{3}$", iid):
            continue
        if iid == "ID":
            continue
        rows.append(
            {
                "id": iid,
                "en": cells[1],
                "ar": cells[2],
                "state": cells[3],
                "kcal": cells[4],
                "p": cells[5],
                "c": cells[6],
                "f": cells[7],
                "fiber": cells[8],
            }
        )
    return rows


@lru_cache(maxsize=1)
def collect_recipe_ingredient_ids() -> set[str]:
    ids: set[str] = set()
    root = BOOK / "part-04-recipes"
    if not root.is_dir():
        return ids
    for p in root.rglob("r-*.md"):
        text = p.read_text(encoding="utf-8")
        for m in re.finditer(r"\b([A-Z]{2}\d{3})\b", text):
            ids.add(m.group(1))
    return ids


def practical_foods() -> list[dict]:
    used = collect_recipe_ingredient_ids() | CORE_IDS
    out = []
    for row in master_rows():
        iid = row["id"]
        if iid in SKIP_IDS:
            continue
        if iid not in used:
            continue
        out.append(row)
    return out


def group_foods(rows: list[dict]) -> list[tuple[str, list[dict]]]:
    buckets: dict[str, list[dict]] = {title: [] for title, _ in GROUPS}
    other: list[dict] = []
    for row in rows:
        prefix = row["id"][:2]
        placed = False
        for title, prefixes in GROUPS:
            if prefix in prefixes:
                buckets[title].append(row)
                placed = True
                break
        if not placed:
            other.append(row)
    result = [(t, buckets[t]) for t, _ in GROUPS if buckets[t]]
    if other:
        result.append(("أخرى", other))
    return result
