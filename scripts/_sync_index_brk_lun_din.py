# -*- coding: utf-8 -*-
"""Sync recipe-index kcal/P from BRK/LUN/DIN worksheets; write change report."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(r"d:\work\projects\Project-Atlas")
INDEX = ROOT / "book" / "recipe-index.md"
FOLDERS = {
    "BRK": ROOT / "book" / "part-04-recipes" / "breakfast",
    "LUN": ROOT / "book" / "part-04-recipes" / "lunch",
    "DIN": ROOT / "book" / "part-04-recipes" / "dinner",
}

# Legacy estimate kcal from convert script (for >15% report)
OLD_KCAL = {
    "BRK-001": 390, "BRK-002": 320, "BRK-003": 420, "BRK-004": 410, "BRK-005": 280,
    "BRK-006": 450, "BRK-007": 360, "BRK-008": 380, "BRK-009": 350, "BRK-010": 340,
    "BRK-011": 430, "BRK-012": 400, "BRK-013": 350, "BRK-014": 360, "BRK-015": 440,
    "BRK-016": 420, "BRK-017": 480, "BRK-018": 330, "BRK-019": 400, "BRK-020": 310,
    "BRK-021": 460, "BRK-022": 470, "BRK-023": 370, "BRK-024": 390, "BRK-025": 300,
    "BRK-026": 450, "BRK-027": 320, "BRK-028": 390, "BRK-029": 410, "BRK-030": 340,
    "LUN-001": 520, "LUN-002": 480, "LUN-003": 430, "LUN-004": 550, "LUN-005": 560,
    "LUN-006": 540, "LUN-007": 580, "LUN-008": 510, "LUN-009": 400, "LUN-010": 560,
    "LUN-011": 470, "LUN-012": 450, "LUN-013": 570, "LUN-014": 420, "LUN-015": 500,
    "LUN-016": 480, "LUN-017": 490, "LUN-018": 530, "LUN-019": 520, "LUN-020": 540,
    "LUN-021": 470, "LUN-022": 450, "LUN-023": 500, "LUN-024": 460, "LUN-025": 440,
    "LUN-026": 430, "LUN-027": 520, "LUN-028": 500, "LUN-029": 530, "LUN-030": 560,
    "LUN-031": 550, "LUN-032": 540, "LUN-033": 480, "LUN-034": 490, "LUN-035": 530,
    "LUN-036": 520, "LUN-037": 510, "LUN-038": 470, "LUN-039": 540, "LUN-040": 420,
    "DIN-001": 420, "DIN-002": 380, "DIN-003": 450, "DIN-004": 360, "DIN-005": 480,
    "DIN-006": 400, "DIN-007": 480, "DIN-008": 430, "DIN-009": 410, "DIN-010": 400,
    "DIN-011": 520, "DIN-012": 440, "DIN-013": 390, "DIN-014": 450, "DIN-015": 400,
    "DIN-016": 390, "DIN-017": 430, "DIN-018": 480, "DIN-019": 460, "DIN-020": 440,
    "DIN-021": 350, "DIN-022": 450, "DIN-023": 420, "DIN-024": 430, "DIN-025": 400,
    "DIN-026": 390, "DIN-027": 460, "DIN-028": 420, "DIN-029": 500, "DIN-030": 380,
    "DIN-031": 480, "DIN-032": 400, "DIN-033": 370, "DIN-034": 450, "DIN-035": 420,
    "DIN-036": 430, "DIN-037": 360, "DIN-038": 410, "DIN-039": 420, "DIN-040": 340,
}


def parse_per_serving(text: str) -> tuple[int, str]:
    m = re.search(
        r"### لكل حصة[^\n]*\n\|[^\n]+\n\|[^\n]+\n\| (\d+) \| ([0-9.]+) \|",
        text,
    )
    if not m:
        raise ValueError("no per-serving table")
    return int(m.group(1)), m.group(2)


def rid_from_h1(text: str) -> str:
    m = re.search(r"^# ((?:BRK|LUN|DIN)-\d{3})", text, re.M)
    if not m:
        raise ValueError("no recipe id")
    return m.group(1)


def main() -> None:
    by_id: dict[str, tuple[int, str, Path]] = {}
    for prefix, folder in FOLDERS.items():
        for path in sorted(folder.glob("r-*.md")):
            text = path.read_text(encoding="utf-8")
            if "محسوبة من القاموس" not in text:
                raise SystemExit(f"missing worksheet: {path}")
            if "تقدير" in text:
                raise SystemExit(f"still has تقدير: {path}")
            for req in ("Hero:", "## التخزين", "## إعادة التسخين", "## تجهيز مسبق", "## بدائل", "## الوسوم الرسمية"):
                if req not in text:
                    raise SystemExit(f"missing {req}: {path}")
            rid = rid_from_h1(text)
            kcal, prot = parse_per_serving(text)
            by_id[rid] = (kcal, prot, path)

    assert len(by_id) == 110, f"expected 110, got {len(by_id)}"

    idx = INDEX.read_text(encoding="utf-8")
    index_changed = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal index_changed
        rid = match.group(1)
        if rid not in by_id:
            return match.group(0)
        kcal, prot, _ = by_id[rid]
        parts = match.group(0).split("|")
        old_k, old_p = parts[4].strip(), parts[5].strip()
        if old_k != str(kcal) or old_p != str(prot):
            index_changed += 1
        parts[4] = f" {kcal} "
        parts[5] = f" {prot} "
        return "|".join(parts)

    idx2 = re.sub(r"^\| ((?:BRK|LUN|DIN)-\d{3}) \|.*$", repl, idx, flags=re.M)
    INDEX.write_text(idx2, encoding="utf-8")

    significant = []
    for rid, (kcal, prot, _) in sorted(by_id.items()):
        old = OLD_KCAL.get(rid)
        if not old:
            continue
        pct = 100.0 * (kcal - old) / old
        if abs(pct) > 15:
            significant.append(
                {"id": rid, "old_kcal": old, "new_kcal": kcal, "new_p": prot, "pct": round(pct, 1)}
            )

    report = {
        "updated_recipe_files": 110,
        "brk": 30,
        "lun": 40,
        "din": 40,
        "index_rows_changed": index_changed,
        "legacy_estimate_gone": True,
        "kcal_change_gt_15pct": significant,
        "kcal_change_gt_15pct_count": len(significant),
    }
    out = ROOT / "book" / "_brk_lun_din_convert_report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
