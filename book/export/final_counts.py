# -*- coding: utf-8 -*-
import re
from pathlib import Path
from collections import Counter

t = Path(r"c:\Users\mom46\Downloads\diet-handbook-egyptian-expanded-v6 (1).html").read_text(
    encoding="utf-8"
)
articles = re.findall(r'<article[^>]*class="[^"]*\brecipe-card\b[^"]*"[^>]*>', t)
touch = [a for a in articles if "touch-recipe" in a]
with_dc = re.findall(r'<article[^>]*data-component="recipe-card"[^>]*>', t)
steps = []
for b in re.finditer(r'<ol[^>]*steps-detailed[^>]*>(.*?)</ol>', t, re.DOTALL):
    for li in re.findall(r"<li[^>]*>(.*?)</li>", b.group(1), re.DOTALL):
        steps.append(re.sub(r"<[^>]+>", "", li).strip())

wi = re.search(r'<article[^>]*id="weeks-index"[^>]*>(.*?)</article>', t, re.DOTALL)
wi_block = wi.group(1) if wi else ""

patterns = [
    "قم ب","يجب","ثم","اخلط","ضع","اتركه","قلّب","اغسل","استخدم","يمكنك","قم","احرص","تأكد",
    "بعد ذلك","في البداية","على نار","سخّن","اخبز","اشوي","اسلق","صب","يرش","يفضل","باستخدام",
    "لتحضير","يُضاف","يضاف","يُطهى","يطهى","حتى ينضج","في الفرن","نار هادئة","نار متوسطة",
    "نار عالية","بعدها","أولاً","اولاً","قطّع","صبّ","انزل","نزّل","حط","ضيف","سيب","عشان","لحد","كويس","مش","قدّم","شوّح","اعمل","ادخل","اغلي","حرّك","زيّن","اسكب","أضف","اضف",
]
c = Counter()
for s in steps:
    for p in patterns:
        if p in s:
            c[p] += s.count(p)

out = [
    f"recipe-card articles: {len(articles)}",
    f"touch-recipe articles: {len(touch)}",
    f"data-component recipe-card: {len(with_dc)}",
    f"recipe-NEW-* ids: {len(re.findall(r'id=\"recipe-NEW-', t))}",
    f"meal-day: {len(re.findall(r'data-component=\"meal-day\"', t))}",
    f"steps-detailed li total: {len(steps)}",
    f"legacy-recipe-anchor: {t.count('legacy-recipe-anchor')}",
    f"week-day-link in weeks-index: {wi_block.count('week-day-link')}",
    f"main closes before expanded: {t.find('</main>') < t.find('expanded-recipes')}",
    "",
    "TOP 30 phrase hits in ALL steps:",
]
for p, n in c.most_common(30):
    out.append(f"  {n:3d}  {p}")

Path(r"d:\work\projects\Project-Atlas\book\export\final_counts.txt").write_text(
    "\n".join(out), encoding="utf-8"
)
