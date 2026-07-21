# -*- coding: utf-8 -*-
import re
from pathlib import Path

for p in sorted(Path("book/part-04-recipes/sauces").glob("r-*.md")):
    t = p.read_text(encoding="utf-8")
    rid = re.search(r"\*\*معرّف الوصفة:\*\*\s*`([^`]+)`", t)
    title = re.search(r"^#\s+(.+)", t, re.M)
    print(f"{rid.group(1) if rid else '?'}\t{(title.group(1) if title else p.name)[:80]}")
