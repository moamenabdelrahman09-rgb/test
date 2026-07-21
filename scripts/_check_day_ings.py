# -*- coding: utf-8 -*-
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
t = Path("book/export/handbook-composed.html").read_text(encoding="utf-8")
print("meal-day-compact", t.count("meal-day-compact"))
print("data-component meal-day", t.count('data-component="meal-day"'))
m = re.search(r'data-component="meal-day".{0,200}', t)
print("sample", m.group(0) if m else None)

# section per meal-day card
blocks = re.findall(
    r'<section[^>]*data-component="meal-day"[^>]*>.*?</section>'
    r'|<article[^>]*data-component="meal-day"[^>]*>.*?</article>'
    r'|<div[^>]*data-component="meal-day"[^>]*>.*?</div>',
    t,
    re.S,
)
print("blocks", len(blocks))
if not blocks:
    # fall back: split by meal-day-compact class open tags
    opens = [m.start() for m in re.finditer(r'class="[^"]*meal-day-compact[^"]*"', t)]
    print("opens", len(opens))
    if opens:
        chunk = t[opens[0] : opens[0] + 3500]
        print(chunk[:800])
        for sid, body in re.findall(
            r'<article class="meal-slot meal-slot-row" data-slot="([^"]+)">(.*?)</article>',
            chunk,
            re.S,
        ):
            print(sid, "ings", "slot-ings" in body, "li", body.count("<li>"))
else:
    for bi, block in enumerate(blocks[:3], 1):
        title = re.search(r'class="day-title">([^<]+)', block)
        print("\n==", title.group(1) if title else bi)
        for sid, body in re.findall(
            r'<article class="meal-slot meal-slot-row" data-slot="([^"]+)">(.*?)</article>',
            block,
            re.S,
        ):
            print(f"  {sid}: ings={'slot-ings' in body} li={body.count('<li>')}")
