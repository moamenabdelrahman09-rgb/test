# -*- coding: utf-8 -*-
import re
from collections import Counter
from pathlib import Path

path = Path(r"c:\Users\mom46\Downloads\diet-handbook-egyptian-expanded-v6 (1).html")
text = path.read_text(encoding="utf-8")
lines = text.splitlines()

# Counts using data-component and article tags
recipe_cards = list(
    re.finditer(
        r'<article[^>]*data-component="recipe-card"[^>]*class="[^"]*recipe-card[^"]*"[^>]*>',
        text,
    )
)
# fallback if attribute order differs
if not recipe_cards:
    recipe_cards = list(
        re.finditer(
            r'<article[^>]*class="[^"]*recipe-card[^"]*"[^>]*data-component="recipe-card"[^>]*>',
            text,
        )
    )
if not recipe_cards:
    recipe_cards = list(
        re.finditer(r'<article[^>]*class="[^"]*\brecipe-card\b[^"]*"[^>]*>', text)
    )

meal_days = list(
    re.finditer(r'<section[^>]*data-component="meal-day"[^>]*>', text)
)
touch_recipes = list(
    re.finditer(
        r'<article[^>]*class="[^"]*\btouch-recipe\b[^"]*"[^>]*data-component="recipe-card"[^>]*>',
        text,
    )
)
if not touch_recipes:
    touch_recipes = list(
        re.finditer(r'<article[^>]*class="[^"]*\btouch-recipe\b[^"]*"[^>]*>', text)
    )

non_touch_recipe_cards = []
for m in recipe_cards:
    tag = m.group()
    if "touch-recipe" not in tag:
        non_touch_recipe_cards.append(m)

print("=== COUNTS ===")
print(f"recipe-card (article): {len(recipe_cards)}")
print(f"meal-day (section): {len(meal_days)}")
print(f"touch-recipe (article): {len(touch_recipes)}")
print(f"recipe-card WITHOUT touch-recipe: {len(non_touch_recipe_cards)}")
print(f"line count: {len(lines)}")

# section-recipes by id
sec_recipes = list(re.finditer(r'id="section-recipes"', text))
print(f"id=section-recipes: {len(sec_recipes)}")

# Extract recipe samples
def parse_recipe(start_pos):
    end_m = re.search(r"</article>", text[start_pos:])
    chunk = text[start_pos : start_pos + end_m.end()] if end_m else text[start_pos : start_pos + 5000]
    title_m = re.search(r'<h2[^>]*class="[^"]*recipe-title[^"]*"[^>]*>(.*?)</h2>', chunk, re.DOTALL)
    if not title_m:
        title_m = re.search(r"<h2[^>]*>(.*?)</h2>", chunk, re.DOTALL)
    title = re.sub(r"<[^>]+>", "", title_m.group(1)).strip() if title_m else "NO TITLE"
    steps_block = re.search(
        r'<ol[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ol>', chunk, re.DOTALL
    )
    steps = []
    if steps_block:
        for li in re.findall(r"<li[^>]*>(.*?)</li>", steps_block.group(1), re.DOTALL):
            steps.append(re.sub(r"<[^>]+>", "", li).strip())
    rid = re.search(r'id="([^"]+)"', chunk[:300])
    return {
        "id": rid.group(1) if rid else "?",
        "title": title,
        "steps": steps,
        "line": text[:start_pos].count("\n") + 1,
        "is_touch": "touch-recipe" in chunk[:400],
    }

print("\n=== 3 RECIPE SAMPLES ===")
for i, m in enumerate(recipe_cards[:3], 1):
    r = parse_recipe(m.start())
    print(f"\n--- Sample {i} (line {r['line']}, id={r['id']}, touch={r['is_touch']}) ---")
    print(f"Title: {r['title']}")
    for j, step in enumerate(r["steps"], 1):
        print(f"  {j}. {step}")

# Dialect - all steps-detailed li (ol or ul)
all_steps = []
for block in re.finditer(
    r'<ol[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ol>', text, re.DOTALL
):
    for li in re.findall(r"<li[^>]*>(.*?)</li>", block.group(1), re.DOTALL):
        step_text = re.sub(r"<[^>]+>", "", li).strip()
        if step_text:
            all_steps.append(step_text)

print(f"\n=== DIALECT: {len(all_steps)} steps-detailed li items ===")

fusha_patterns = [
    "قم ب", "يجب", "ثم", "اخلط", "ضع", "اتركه", "اتركي", "قلّب", "اقلب", "اغسل", "استخدم", "يمكنك",
    "قم", "احرص", "تأكد", "بعد ذلك", "في البداية", "على نار", "قمي", "ضعي", "اخلطي", "اغسلي",
    "استخدمي", "اترك", "اتركها", "يُنصح", "ينصح", "يُفضل", "يفضل", "قم بتحضير", "من ثم", "عليك",
    "يجب عليك", "تأكدي", "احرصي", "ابدأ ب", "قم بتقطيع", "قم بتسخين", "قم بغسل", "قم بخلط",
    "قم بوضع", "قم بإضافة", "أضف", "اضف", "أضيف", "اضيف", "سخّن", "سخن", "سخني", "قطّع", "قطع",
    "اغلي", "يُطهى", "يطهى", "يترك", "يُترك", "في مقلاة", "في وعاء", "في طنجرة", "باستخدام",
    "لتحضير", "لإعداد", "من المهم", "من الضروري", "حتى ينضج", "حتى تنضج", "عندما ينضج",
    "بمجرد", "قم بتقليب", "حرّك", "حرك", "حركي", "اخلط جيداً", "اخلط جيدا", "يُقدّم", "يقدم",
    "يُزيّن", "يزين", "زيّن", "يُرش", "يرش", "رشّ", "صبّ", "صب", "اسكب", "يُضاف", "يضاف",
    "يُخلط", "يخلط", "يُقلب", "يقلب", "يُغسل", "يغسل", "يُقطع", "يقطع", "يُسخن", "يسخن",
    "أولاً", "اولاً", "أخيراً", "اخيراً", "بعدها", "ثمّ", "لاحقاً", "لاحقا", "يمكن", "ينبغي",
    "لا بد من", "من الأفضل", "تأكد من", "احرص على", "على نار هادئة", "على نار متوسطة",
    "نار هادئة", "نار متوسطة", "نار عالية", "في الفرن", "يُخبز", "يخبز", "اخبز", "يُشوى",
    "يشوى", "اشوي", "يُسلق", "يسلق", "اسلق", "يُقلى", "يقلى", "اقلى", "اقلي", "اتركه يبرد",
    "اتركها تبرد", "يُترك حتى", "اتركه حتى", "اتركها حتى", "ضع في", "ضعي في", "قلبي", "اقلبي",
    "ابدأ بتحضير", "علاوة على ذلك", "يُطهى على", "يُطهى في", "قم بتحميص", "اتركيها", "اتركيه",
    "اخلطهم", "اخلطيها", "من ثم", "هناك", "عليكِ", "أضيفي", "اضيفي", "اسكبي", "زين", "رش",
    "بعد ذلك", "في البداية قم",
]

phrase_counts = Counter()
for step in all_steps:
    for pat in fusha_patterns:
        c = step.count(pat)
        if c:
            phrase_counts[pat] += c

print("Top 30 fusha/non-Egyptian phrases:")
for phrase, count in phrase_counts.most_common(30):
    print(f"  {count:4d}  {phrase}")

# Also find steps that look fusha but weren't in list - common verbs at start
extra = Counter()
fusha_start = re.compile(
    r"^(قم|ضع|ضعي|اخلط|اغسل|استخدم|اترك|قلب|اقلب|أضف|اضف|سخن|قطع|حرك|صب|اسكب|ثم|احرص|تأكد|يجب|يمكن)"
)
for step in all_steps:
    m = fusha_start.match(step)
    if m:
        extra[m.group(1)] += 1
print("\nSteps starting with fusha imperative (extra):")
for w, c in extra.most_common(15):
    print(f"  {c:4d}  ^{w}")

# section-recipes structure
print("\n=== SECTION-RECIPES (id=section-recipes) ===")
sm = re.search(r'<section[^>]*id="section-recipes"[^>]*>', text)
if sm:
    start = sm.start()
    end_m = re.search(r"</section>", text[sm.end() :])
    sec = text[sm.start() : sm.end() + end_m.end()] if end_m else text[start : start + 100000]
    print(f"Starts line {text[:start].count(chr(10))+1}")
    print(f"Section length chars: {len(sec)}")
    print(f"touch-category-section: {len(re.findall(r'touch-category-section', sec))}")
    print(f"legacy-recipe-anchor: {len(re.findall(r'legacy-recipe-anchor', sec))}")
    print(f"touch-recipe articles: {len(re.findall(r'<article[^>]*touch-recipe', sec))}")
    print(f"recipe-card articles total: {len(re.findall(r'<article[^>]*recipe-card', sec))}")

# part-divider
print("\n=== PART-DIVIDER ===")
for m in re.finditer(r'<section[^>]*data-component="part-divider"[^>]*>', text):
    tag = m.group()
    lid = re.search(r'id="([^"]+)"', tag)
    line_num = text[: m.start()].count("\n") + 1
    # get h1 inside section
    rest = text[m.end() : m.end() + 1500]
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", rest, re.DOTALL)
    title = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else "?"
    print(f"Line {line_num}, id={lid.group(1) if lid else '?'}: {title}")

# weeks-index
print("\n=== WEEKS-INDEX ===")
wm = re.search(r'<article[^>]*id="weeks-index"[^>]*>', text)
if wm:
    start = wm.start()
    end_m = re.search(r"</article>", text[wm.end() :])
    block = text[start : wm.end() + end_m.end()] if end_m else text[start : start + 8000]
    week_rows = len(re.findall(r"week-index-row", block))
    day_links = len(re.findall(r"week-day-link", block))
    print(f"Starts line {text[:start].count(chr(10))+1}")
    print(f"week-index-row count: {week_rows}")
    print(f"week-day-link count: {day_links}")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", block, re.DOTALL)
    sub = re.search(r'<p class="subtitle"[^>]*>(.*?)</p>', block, re.DOTALL)
    print(f"Title: {re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else '?'}")
    print(f"Subtitle: {re.sub(r'<[^>]+>', '', sub.group(1)).strip() if sub else '?'}")

# DOCTYPE
print("\n=== DOCTYPE/HTML ===")
for m in re.finditer(r"<!DOCTYPE[^>]*>", text, re.I):
    print(f"Line {text[:m.start()].count(chr(10))+1}: {m.group()}")
print(f"<html: {len(re.findall(r'<html\\b', text, re.I))}")
print(f"</html>: {len(re.findall(r'</html>', text, re.I))}")
print(f"<head>: {len(re.findall(r'<head\\b', text, re.I))}")
print(f"<header>: {len(re.findall(r'<header\\b', text, re.I))}")
