# -*- coding: utf-8 -*-
import re
from collections import Counter
from pathlib import Path

text = Path(
    r"c:\Users\mom46\Downloads\diet-handbook-egyptian-expanded-v6 (1).html"
).read_text(encoding="utf-8")

# counts
articles = re.findall(r'<article[^>]*data-component="recipe-card"[^>]*>', text)
articles_all = re.findall(
    r'<article[^>]*class="[^"]*\brecipe-card\b[^"]*"[^>]*>', text
)
touch = [a for a in articles_all if "touch-recipe" in a]
non_touch = [a for a in articles_all if "touch-recipe" not in a]
meal_days = re.findall(r'<section[^>]*data-component="meal-day"[^>]*>', text)

steps = []
for b in re.finditer(
    r'<ol[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ol>', text, re.DOTALL
):
    for li in re.findall(r"<li[^>]*>(.*?)</li>", b.group(1), re.DOTALL):
        steps.append(re.sub(r"<[^>]+>", "", li).strip())

# weeks index
wi = re.search(r'<article[^>]*id="weeks-index"[^>]*>(.*?)</article>', text, re.DOTALL)
wi_block = wi.group(1) if wi else ""

# fusha - user requested patterns + borderline cooking register
patterns = [
    ("قم ب", r"قم ب"),
    ("يجب", r"يجب"),
    ("ثم", r"\bثم\b"),
    ("اخلط", r"اخلط"),
    ("ضع", r"\bضع\b"),
    ("اتركه", r"اتركه"),
    ("قلّب", r"قلّب"),
    ("اغسل", r"اغسل"),
    ("استخدم", r"استخدم"),
    ("يمكنك", r"يمكنك"),
    ("قم", r"\bقم\b"),
    ("احرص", r"احرص"),
    ("تأكد", r"تأكد"),
    ("بعد ذلك", r"بعد ذلك"),
    ("في البداية", r"في البداية"),
    ("على نار", r"على نار"),
    ("سخّن", r"سخّن"),
    ("سخن", r"\bسخن\b"),
    ("اخبز", r"اخبز"),
    ("اشوي", r"اشوي"),
    ("اسلق", r"اسلق"),
    ("صب", r"\bصب\b"),
    ("يرش", r"يرش"),
    ("يُضاف", r"يُضاف|يضاف"),
    ("يُطهى", r"يُطهى|يطهى"),
    ("باستخدام", r"باستخدام"),
    ("لتحضير", r"لتحضير"),
    ("يفضل", r"يفضل"),
    ("ينصح", r"ينصح|يُنصح"),
    ("حتى ينضج", r"حتى ينضج"),
    ("في مقلاة", r"في مقلاة"),
    ("في الفرن", r"في الفرن"),
    ("نار هادئة", r"نار هادئة"),
    ("نار متوسطة", r"نار متوسطة"),
    ("نار عالية", r"نار عالية"),
    ("بعدها", r"بعدها"),
    ("أولاً", r"أولاً|اولاً"),
    ("أخيراً", r"أخيراً|اخيراً"),
    ("قطّع", r"قطّع"),
    ("حرّك", r"حرّك"),
]

egyptian = [
    ("حط", r"\bحط\b"),
    ("نزّل/انزل", r"نزّل|انزل"),
    ("سيب", r"\bسيب\b"),
    ("ضيف", r"\bضيف\b"),
    ("عشان", r"عشان"),
    ("لحد", r"لحد"),
    ("كويس", r"كويس"),
    ("مش", r"\bمش\b"),
    ("هتكون", r"هتكون"),
    ("ادخلها", r"ادخلها"),
    ("اعمل", r"اعمل"),
    ("قدّم", r"قدّم|قدم"),
    ("دوس", r"دوس"),
    ("هتحتاج", r"هتحتاج"),
]

out = []
out.append("COUNTS")
out.append(f"recipe-card articles (data-component): {len(articles)}")
out.append(f"recipe-card articles (class): {len(articles_all)}")
out.append(f"touch-recipe articles: {len(touch)}")
out.append(f"non-touch recipe-card articles: {len(non_touch)}")
out.append(f"meal-day sections: {len(meal_days)}")
out.append(f"steps-detailed li: {len(steps)}")
out.append(f"legacy-recipe-anchor: {text.count('legacy-recipe-anchor')}")
out.append(f"week-index-row: {wi_block.count('week-index-row')}")
out.append(f"week-day-link: {wi_block.count('week-day-link')}")

out.append("\nNON-TOUCH RECIPE IDS")
for a in non_touch[:10]:
    m = re.search(r'id="([^"]+)"', a)
    out.append(m.group(1) if m else a[:120])

out.append("\nFUSHA/BORDERLINE IN STEPS (top 30)")
c = Counter()
for label, pat in patterns:
    rx = re.compile(pat)
    n = sum(len(rx.findall(s)) for s in steps)
    if n:
        c[label] = n
for label, n in c.most_common(30):
    out.append(f"  {n:3d}  {label}")

out.append("\nEGYPTIAN MARKERS IN STEPS (top 15)")
ce = Counter()
for label, pat in egyptian:
    rx = re.compile(pat)
    n = sum(len(rx.findall(s)) for s in steps)
    if n:
        ce[label] = n
for label, n in ce.most_common(15):
    out.append(f"  {n:3d}  {label}")

out.append("\nZERO-COUNT USER FUSHA PATTERNS")
zero = ["قم ب","يجب","ثم","ضع","اتركه","اغسل","استخدم","يمكنك","احرص","تأكد","بعد ذلك","في البداية"]
for z in zero:
    n = sum(1 for s in steps if z in s)
    out.append(f"  {z}: {n}")

Path(r"d:\work\projects\Project-Atlas\book\export\counts2.txt").write_text(
    "\n".join(out), encoding="utf-8"
)
