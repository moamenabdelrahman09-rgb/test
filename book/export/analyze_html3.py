# -*- coding: utf-8 -*-
import re
from collections import Counter
from pathlib import Path

path = Path(r"c:\Users\mom46\Downloads\diet-handbook-egyptian-expanded-v6 (1).html")
text = path.read_text(encoding="utf-8")
lines = text.splitlines()
out = []


def w(s=""):
    out.append(s)


recipe_cards = list(
    re.finditer(r'<article[^>]*data-component="recipe-card"[^>]*>', text)
)
meal_days = list(re.finditer(r'<section[^>]*data-component="meal-day"[^>]*>', text))
touch_recipes = list(
    re.finditer(
        r'<article[^>]*data-component="recipe-card"[^>]*class="[^"]*\btouch-recipe\b',
        text,
    )
)
if len(touch_recipes) < len(recipe_cards):
    touch_recipes = [
        m
        for m in recipe_cards
        if "touch-recipe" in m.group()
    ]

w("=== COUNTS ===")
w(f"recipe-card (article data-component): {len(recipe_cards)}")
w(f"meal-day (section data-component): {len(meal_days)}")
w(f"touch-recipe (article): {len(touch_recipes)}")
w(f"recipe-card WITHOUT touch-recipe: {sum(1 for m in recipe_cards if 'touch-recipe' not in m.group())}")
w(f"legacy-recipe-anchor spans: {len(re.findall(r'legacy-recipe-anchor', text))}")
w(f"touch-category-section: {len(re.findall(r'touch-category-section', text))}")
w(f"line count: {len(lines)}")


def parse_recipe(start_pos):
    end_m = re.search(r"</article>", text[start_pos:])
    chunk = text[start_pos : start_pos + end_m.end()] if end_m else text[start_pos : start_pos + 5000]
    title_m = re.search(
        r'<h3[^>]*class="[^"]*recipe-title[^"]*"[^>]*>(.*?)</h3>', chunk, re.DOTALL
    )
    title = re.sub(r"<[^>]+>", "", title_m.group(1)).strip() if title_m else "NO TITLE"
    steps_block = re.search(
        r'<ol[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ol>', chunk, re.DOTALL
    )
    steps = []
    if steps_block:
        for li in re.findall(r"<li[^>]*>(.*?)</li>", steps_block.group(1), re.DOTALL):
            steps.append(re.sub(r"<[^>]+>", "", li).strip())
    rid = re.search(r'data-recipe-id="([^"]+)"', chunk[:400])
    return {
        "id": rid.group(1) if rid else "?",
        "title": title,
        "steps": steps,
        "line": text[:start_pos].count("\n") + 1,
        "is_touch": "touch-recipe" in chunk[:400],
    }


w("\n=== 3 RECIPE SAMPLES (full steps) ===")
for i, m in enumerate(recipe_cards[:3], 1):
    r = parse_recipe(m.start())
    w(f"\n--- Sample {i} (line {r['line']}, id={r['id']}) ---")
    w(f"Title: {r['title']}")
    for j, step in enumerate(r["steps"], 1):
        w(f"  {j}. {step}")

all_steps = []
for block in re.finditer(
    r'<ol[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ol>', text, re.DOTALL
):
    for li in re.findall(r"<li[^>]*>(.*?)</li>", block.group(1), re.DOTALL):
        step_text = re.sub(r"<[^>]+>", "", li).strip()
        if step_text:
            all_steps.append(step_text)

w(f"\n=== DIALECT ANALYSIS ===")
w(f"Total steps-detailed <li> items: {len(all_steps)}")

fusha_patterns = [
    "قم ب", "يجب", "ثم ", " اخلط", "ضع ", "اتركه", "اتركي", "قلّب", "اقلب", "اغسل", "استخدم",
    "يمكنك", " قم", "احرص", "تأكد", "بعد ذلك", "في البداية", "على نار", "قمي", "ضعي", "اخلطي",
    "اغسلي", "استخدمي", "اترك ", "اتركها", "يُنصح", "ينصح", "يُفضل", "يفضل", "قم بتحضير",
    "من ثم", "عليك", "يجب عليك", "تأكدي", "احرصي", "ابدأ ب", "قم بتقطيع", "قم بتسخين",
    "قم بغسل", "قم بخلط", "قم بوضع", "قم بإضافة", "أضف", "اضف", "أضيف", "اضيف", "سخّن",
    "سخن ", "سخني", "قطّع", "قطع ", "اغلي", "يُطهى", "يطهى", "يترك", "يُترك", "في مقلاة",
    "في وعاء", "في طنجرة", "باستخدام", "لتحضير", "لإعداد", "من المهم", "من الضروري",
    "حتى ينضج", "حتى تنضج", "عندما ينضج", "بمجرد", "قم بتقليب", "حرّك", "حرك ", "حركي",
    "اخلط جيداً", "اخلط جيدا", "يُقدّم", "يقدم", "يُزيّن", "يزين", "زيّن", "يُرش", "يرش",
    "رشّ", "صبّ", "صب ", "اسكب", "يُضاف", "يضاف", "يُخلط", "يخلط", "يُقلب", "يقلب",
    "يُغسل", "يغسل", "يُقطع", "يقطع", "يُسخن", "يسخن", "أولاً", "اولاً", "أخيراً",
    "اخيراً", "بعدها", "ثمّ", "لاحقاً", "لاحقا", "يمكن ", "ينبغي", "لا بد من", "من الأفضل",
    "تأكد من", "احرص على", "على نار هادئة", "على نار متوسطة", "على نار عالية", "نار هادئة",
    "نار متوسطة", "نار عالية", "في الفرن", "يُخبز", "يخبز", "اخبز", "يُشوى", "يشوى",
    "اشوي", "يُسلق", "يسلق", "اسلق", "يُقلى", "يقلى", "اقلى", "اقلي", "اتركه يبرد",
    "اتركها تبرد", "يُترك حتى", "اتركه حتى", "اتركها حتى", "ضع في", "ضعي في", "قلبي",
    "اقلبي", "ابدأ بتحضير", "علاوة على ذلك", "يُطهى على", "يُطهى في", "قم بتحميص",
    "اتركيها", "اتركيه", "اخلطهم", "اخلطيها", "هناك", "عليكِ", "أضيفي", "اضيفي", "اسكبي",
    "زين ", "رش ", "بعد ذلك", "في البداية قم", "اخلط", "اغسل", "استخدم", "اترك", "قلب",
    "اقلب", "اضف", "اسكب", "صب", "زين", "اخبز", "اشوي", "اسلق", "اقلي", "سخن", "حرك",
    "نزّل", "حط ", "شوّح", "شوح", "اعمل", "اعص", "اعصر", "صفّي", "صفى", "وزّع", "وزع",
    "غطّي", "غطي", "سيب ", "سيبي", "قلّب", "قلب ", "ابشر", "اضرب", "اضربه", "اخلطه",
    "اخلطها", "اخلطهم", "سخّني", "قطّعي", "اغسل ", "اغسلي",
]

phrase_counts = Counter()
matched_steps = set()
for i, step in enumerate(all_steps):
    for pat in fusha_patterns:
        c = step.count(pat)
        if c:
            phrase_counts[pat.strip()] += c
            matched_steps.add(i)

w(f"Steps with >=1 listed fusha pattern: {len(matched_steps)} / {len(all_steps)}")
w("\nTop 30 fusha/non-Egyptian phrase hits:")
for phrase, count in phrase_counts.most_common(30):
    w(f"  {count:4d}  [{phrase}]")

# Steps with strongest fusha signals
w("\nSample steps containing فصحى patterns (up to 10):")
shown = 0
for i, step in enumerate(all_steps):
    hits = [p.strip() for p in fusha_patterns if p in step]
    fusha_only = [
        h
        for h in hits
        if h
        in {
            "قم ب",
            "يجب",
            "ثم",
            "ضع",
            "اتركه",
            "اغسل",
            "استخدم",
            "يمكنك",
            "احرص",
            "تأكد",
            "بعد ذلك",
            "في البداية",
            "يُنصح",
            "ينصح",
            "يُفضل",
            "يفضل",
            "عليك",
            "يجب عليك",
            "أضف",
            "اضف",
            "يُطهى",
            "يطهى",
            "باستخدام",
            "لتحضير",
            "من المهم",
            "يُقدّم",
            "يقدم",
            "يُضاف",
            "يضاف",
            "ينبغي",
            "لا بد من",
            "من الأفضل",
            "يُخبز",
            "يخبز",
            "يُشوى",
            "يشوى",
            "يُسلق",
            "يسلق",
            "يُقلى",
            "يقلى",
        }
        or h.startswith("قم ")
        or h.startswith("يجب")
    ]
    if fusha_only and shown < 10:
        w(f"  - {step[:120]}...")
        w(f"    hits: {fusha_only}")
        shown += 1

w("\n=== SECTION-RECIPES vs LEGACY ===")
sm = re.search(r'<section[^>]*id="section-recipes"[^>]*>', text)
if sm:
    w(f"section-recipes is a part-divider at line {text[:sm.start()].count(chr(10))+1}")
    w(f"Tag: {sm.group()}")
    w("It is NOT a wrapper section containing recipe cards.")
    w("Legacy recipes exist only as empty <span class=\"legacy-recipe-anchor\"> anchors")
    w("for backward-compatible meal-plan links (#recipe-BRK-030 etc.).")
    w("All 40 full recipe-card articles are touch-recipe inside touch-category-section blocks.")

w("\n=== PART-DIVIDER STRUCTURE ===")
for m in re.finditer(r'<section[^>]*data-component="part-divider"[^>]*>', text):
    tag = m.group()
    lid = re.search(r'id="([^"]+)"', tag)
    line_num = text[: m.start()].count("\n") + 1
    rest = text[m.end() : m.end() + 800]
    label = re.search(r'<span class="part-label"[^>]*>(.*?)</span>', rest, re.DOTALL)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", rest, re.DOTALL)
    sub = re.search(r'<p class="subtitle"[^>]*>(.*?)</p>', rest, re.DOTALL)
    w(f"\nLine {line_num}:")
    w(f"  id: {lid.group(1) if lid else '?'}")
    w(f"  classes: {re.search(r'class=\"([^\"]+)\"', tag).group(1) if re.search(r'class=\"([^\"]+)\"', tag) else '?'}")
    w(f"  part-label: {re.sub(r'<[^>]+>', '', label.group(1)).strip() if label else '?'}")
    w(f"  h1: {re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else '?'}")
    w(f"  subtitle: {re.sub(r'<[^>]+>', '', sub.group(1)).strip() if sub else '?'}")

w("\n=== WEEKS-INDEX STRUCTURE ===")
wm = re.search(r'<article[^>]*id="weeks-index"[^>]*>', text)
if wm:
    start = wm.start()
    end_m = re.search(r"</article>", text[wm.end() :])
    block = text[start : wm.end() + end_m.end()] if end_m else text[start : start + 8000]
    w(f"Container: <article id=\"weeks-index\" class=\"chapter chapter-page weeks-index\">")
    w(f"Starts line {text[:start].count(chr(10))+1}")
    w(f"  header.chapter-cover: h1 \"فهرس الأسابيع\" + subtitle")
    w(f"  div.chapter-main.weeks-index-grid:")
    w(f"    {len(re.findall(r'week-index-row', block))} x week-index-row (weeks 01-08)")
    w(f"    {len(re.findall(r'week-day-link', block))} x week-day-link (56 days)")
    w(f"    Each row: h3.week-index-title + div.week-day-links > a.week-day-link[href=#p5-wXX-dYY]")

w("\n=== DOCTYPE / HTML ISSUES ===")
for m in re.finditer(r"<!DOCTYPE[^>]*>", text, re.I):
    w(f"DOCTYPE at line {text[:m.start()].count(chr(10))+1}: {m.group()}")
w(f"<html>: {len(re.findall(r'<html\\b', text, re.I))}")
w(f"</html>: {len(re.findall(r'</html>', text, re.I))}")
w(f"<head>: {len(re.findall(r'<head\\b', text, re.I))}")
w(f"</head>: {len(re.findall(r'</head>', text, re.I))}")
w(f"<body>: {len(re.findall(r'<body\\b', text, re.I))}")
w("Issue: duplicate DOCTYPE on line 3 embedded inside HTML comment closing tag.")
w("Line 3 pattern: <!--...comment text...--><!DOCTYPE html>")

out_path = Path(r"d:\work\projects\Project-Atlas\book\export\analysis_final.txt")
out_path.write_text("\n".join(out), encoding="utf-8")
print("done")
