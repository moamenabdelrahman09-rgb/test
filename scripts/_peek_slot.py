# -*- coding: utf-8 -*-
import re
from pathlib import Path

t = Path("book/export/handbook-composed.html").read_text(encoding="utf-8")
m = re.search(
    r'<article class="meal-slot meal-slot-row".*?</article>',
    t,
    re.S,
)
print(m.group(0)[:2500] if m else "none")
