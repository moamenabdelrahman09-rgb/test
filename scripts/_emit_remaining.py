#!/usr/bin/env python3
"""Emit only recipes not yet converted (missing محسوبة من القاموس)."""
import re
from pathlib import Path

# Re-use main converter by exec
exec(open(Path(__file__).parent / "_convert_brk_lun_din.py", encoding="utf-8").read().split("# ===================== WRITE + INDEX =====================")[0])

ROOT = Path(r"d:/work/projects/Project-Atlas")
RECIPES = ROOT / "book" / "part-04-recipes"
MARKER = "محسوبة من القاموس"

pending = []
for r in RECIPES_DEF:
    if MARKER in r["path"].read_text(encoding="utf-8"):
        continue
    pending.append(r)

for r in pending:
    r["path"].write_text(r["text"], encoding="utf-8")

print(f"Wrote {len(pending)} pending recipes")
