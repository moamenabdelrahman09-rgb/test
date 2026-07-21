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


w("=== LINE COUNT ===")
w(str(len(lines)))

w("\n=== COUNTS ===")
recipe_card_count = len(re.findall(r'class="[^"]*\brecipe-card\b', text))
meal_day_count = len(re.findall(r'class="[^"]*\bmeal-day\b', text))
touch_recipe_count = len(re.findall(r'class="[^"]*\btouch-recipe\b', text))
section_recipes_count = len(re.findall(r'class="[^"]*\bsection-recipes\b', text))
w(f"recipe-card: {recipe_card_count}")
w(f"meal-day: {meal_day_count}")
w(f"touch-recipe: {touch_recipe_count}")
w(f"section-recipes: {section_recipes_count}")

w("\n=== DOCTYPE/HTML ISSUES ===")
for pat, name in [
    (r"<!DOCTYPE", "DOCTYPE"),
    (r"<html", "<html"),
    (r"</html>", "</html>"),
    (r"<head", "<head"),
    (r"</head>", "</head>"),
    (r"<body", "<body"),
    (r"</body>", "</body>"),
]:
    w(f"{name}: {len(re.findall(pat, text, re.I))}")
for m in re.finditer(r"<!DOCTYPE[^>]*>", text, re.I):
    line_num = text[: m.start()].count("\n") + 1
    w(f"DOCTYPE line {line_num}: {m.group()}")

w("\n=== TOP 25 LINES ===")
for i, line in enumerate(lines[:25], 1):
    w(f"{i}: {line[:150]}")

w("\n=== SECTION-RECIPES ANALYSIS ===")
for m in re.finditer(r'<section[^>]*class="[^"]*section-recipes[^"]*"[^>]*>', text):
    start = m.start()
    line_num = text[:start].count("\n") + 1
    snippet = text[start : start + 500].replace("\n", " ")
    w(f"section-recipes at line {line_num}")
    w(snippet[:400])
    w("---")

w("\n=== PART-DIVIDER STRUCTURE ===")
part_dividers = list(re.finditer(r'<[^>]+class="[^"]*part-divider[^"]*"[^>]*>', text))
w(f"part-divider elements: {len(part_dividers)}")
for m in part_dividers:
    line_num = text[: m.start()].count("\n") + 1
    tag = m.group()
    ctx_start = max(0, m.start() - 80)
    ctx_end = min(len(text), m.end() + 400)
    ctx = text[ctx_start:ctx_end]
    inner = re.sub(r"<[^>]+>", " ", ctx)
    inner = re.sub(r"\s+", " ", inner).strip()
    w(f"Line {line_num}: {tag}")
    w(f"  Context: {inner[:250]}")
    w("---")

w("\n=== WEEKS-INDEX STRUCTURE ===")
weeks_index_tags = list(re.finditer(r'<[^>]+class="[^"]*weeks-index[^"]*"[^>]*>', text))
w(f"weeks-index elements: {len(weeks_index_tags)}")
for m in weeks_index_tags:
    line_num = text[: m.start()].count("\n") + 1
    w(f"weeks-index at line {line_num}: {m.group()}")

# Try to capture weeks-index block(s)
for i, m in enumerate(weeks_index_tags):
    start = m.start()
    # find closing tag - walk forward for matching section/div
    rest = text[start : start + 8000]
    w(f"\n--- weeks-index block {i + 1} preview (line {text[:start].count(chr(10))+1}) ---")
    w(rest[:2500])

w("\n=== RECIPE CARD SAMPLES ===")
card_starts = [m.start() for m in re.finditer(r'<div[^>]*class="[^"]*recipe-card[^"]*"', text)]
w(f"recipe-card start tags: {len(card_starts)}")

samples = []
for idx, start in enumerate(card_starts):
    end = card_starts[idx + 1] if idx + 1 < len(card_starts) else len(text)
    chunk = text[start:end]
    title_m = re.search(r"<h[23][^>]*>(.*?)</h[23]>", chunk, re.DOTALL)
    title = re.sub(r"<[^>]+>", "", title_m.group(1)).strip() if title_m else "NO TITLE"
    steps_ul = re.search(
        r'<ul[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ul>', chunk, re.DOTALL
    )
    steps = []
    if steps_ul:
        for li in re.findall(r"<li[^>]*>(.*?)</li>", steps_ul.group(1), re.DOTALL):
            steps.append(re.sub(r"<[^>]+>", "", li).strip())
    samples.append({"title": title, "steps": steps, "line": text[:start].count("\n") + 1})

for i, s in enumerate(samples[:3], 1):
    w(f"\n--- SAMPLE {i} (line {s['line']}) ---")
    w(f"Title: {s['title']}")
    w("Steps:")
    for j, step in enumerate(s["steps"], 1):
        w(f"  {j}. {step}")

w("\n=== DIALECT ANALYSIS (steps-detailed li) ===")
all_steps = []
for ul_m in re.finditer(
    r'<ul[^>]*class="[^"]*steps-detailed[^"]*"[^>]*>(.*?)</ul>', text, re.DOTALL
):
    for li in re.findall(r"<li[^>]*>(.*?)</li>", ul_m.group(1), re.DOTALL):
        step_text = re.sub(r"<[^>]+>", "", li).strip()
        if step_text:
            all_steps.append(step_text)

w(f"Total steps-detailed li items: {len(all_steps)}")

fusha_patterns = [
    "قم ب",
    "يجب",
    "ثم",
    "اخلط",
    "ضع",
    "اتركه",
    "اتركي",
    "قلّب",
    "اقلب",
    "اغسل",
    "استخدم",
    "يمكنك",
    "قم",
    "احرص",
    "تأكد",
    "بعد ذلك",
    "في البداية",
    "على نار",
    "قمي",
    "ضعي",
    "اخلطي",
    "اغسلي",
    "استخدمي",
    "اترك",
    "اتركها",
    "يُنصح",
    "ينصح",
    "يُفضل",
    "يفضل",
    "قم بتحضير",
    "من ثم",
    "عليك",
    "عليكِ",
    "يجب عليك",
    "تأكدي",
    "احرصي",
    "ابدأ ب",
    "ابدأي ب",
    "قم بتقطيع",
    "قم بتسخين",
    "قم بغسل",
    "قم بخلط",
    "قم بوضع",
    "قم بإضافة",
    "أضف",
    "اضف",
    "أضيف",
    "اضيف",
    "أضيفي",
    "اضيفي",
    "سخّن",
    "سخن",
    "سخني",
    "قطّع",
    "قطع",
    "اغلي",
    "يُطهى",
    "يطهى",
    "يترك",
    "يُترك",
    "اتركها حتى",
    "اتركه حتى",
    "في مقلاة",
    "في وعاء",
    "في طنجرة",
    "باستخدام",
    "لتحضير",
    "لإعداد",
    "من المهم",
    "من الضروري",
    "حتى ينضج",
    "حتى تنضج",
    "عندما ينضج",
    "عندما تنضج",
    "بمجرد أن",
    "بمجرد",
    "قم بتقليب",
    "حرّك",
    "حرك",
    "حركي",
    "اخلط جيداً",
    "اخلط جيدا",
    "اخلطي جيداً",
    "قلّب جيداً",
    "يُقدّم",
    "يقدم",
    "يُقدَّم",
    "يُزيّن",
    "يزين",
    "زيّن",
    "زين",
    "يُرش",
    "يرش",
    "رشّ",
    "رش",
    "صبّ",
    "صب",
    "اسكب",
    "اسكبي",
    "يُسكب",
    "يُضاف",
    "يضاف",
    "يُخلط",
    "يخلط",
    "يُقلب",
    "يقلب",
    "يُغسل",
    "يغسل",
    "يُقطع",
    "يقطع",
    "يُسخن",
    "يسخن",
    "أولاً",
    "اولاً",
    "أخيراً",
    "اخيراً",
    "بعدها",
    "ثمّ",
    "لاحقاً",
    "لاحقا",
    "علاوة على ذلك",
    "يُطهى على",
    "يُطهى في",
    "قم بتسخين",
    "قم بتحميص",
    "قم بخلط",
    "اتركيها",
    "اتركيه",
    "ضع في",
    "ضعي في",
    "اخلطهم",
    "اخلطيها",
    "قلبي",
    "اقلبي",
    "اغسلي",
    "استخدمي",
    "يمكن",
    "ينبغي",
    "ينبغي عليك",
    "لا بد من",
    "من الأفضل",
    "من الافضل",
    "تأكد من",
    "تأكدي من",
    "احرص على",
    "احرصي على",
    "في البداية قم",
    "ابدأ بتحضير",
    "ابدأي بتحضير",
    "اتركه يبرد",
    "اتركها تبرد",
    "يُترك ليبرد",
    "يُترك حتى",
    "اتركه حتى يبرد",
    "اتركها حتى تبرد",
    "على نار هادئة",
    "على نار متوسطة",
    "على نار عالية",
    "نار هادئة",
    "نار متوسطة",
    "نار عالية",
    "في الفرن",
    "يُخبز",
    "يخبز",
    "اخبز",
    "اخبزي",
    "يُشوى",
    "يشوى",
    "اشوي",
    "اشوي",
    "يُسلق",
    "يسلق",
    "اسلق",
    "اسلقي",
    "يُقلى",
    "يقلى",
    "اقلى",
    "اقلي",
]

phrase_counts = Counter()
steps_with_fusha = 0
for step in all_steps:
    found_any = False
    for pat in fusha_patterns:
        c = step.count(pat)
        if c:
            phrase_counts[pat] += c
            found_any = True
    if found_any:
        steps_with_fusha += 1

w(f"Steps containing at least one fusha pattern: {steps_with_fusha}")
w("\nTop 30 non-Egyptian/fusha phrases:")
for phrase, count in phrase_counts.most_common(30):
    w(f"  {count:4d}  {phrase}")

w("\n=== TOUCH vs LEGACY ===")
w(f"touch-recipe class count: {touch_recipe_count}")
w(f"legacy class mentions: {len(re.findall(r'class=\"[^\"]*legacy[^\"]*\"', text, re.I))}")

sec_matches = list(
    re.finditer(r'<section[^>]*class="[^"]*section-recipes[^"]*"[^>]*>', text)
)
for i, m in enumerate(sec_matches):
    start = m.end()
    # find next </section> at same level - simplistic
    end_m = re.search(r"</section>", text[start:])
    sec_content = text[start : start + end_m.start()] if end_m else text[start : start + 50000]
    w(f"\nsection-recipes #{i+1} (line {text[:m.start()].count(chr(10))+1}):")
    w(f"  recipe-card inside: {len(re.findall(r'recipe-card', sec_content))}")
    w(f"  touch-recipe inside: {len(re.findall(r'touch-recipe', sec_content))}")
    w(f"  meal-day inside: {len(re.findall(r'meal-day', sec_content))}")
    # recipe cards NOT inside touch-recipe
    non_touch_cards = 0
    for cm in re.finditer(r'<div[^>]*class="[^"]*recipe-card[^"]*"[^>]*>', sec_content):
        chunk_end = sec_content.find("</div>", cm.end())
        chunk = sec_content[cm.start() : chunk_end + 6] if chunk_end != -1 else sec_content[cm.start() : cm.start() + 2000]
        if "touch-recipe" not in chunk:
            non_touch_cards += 1
    w(f"  recipe-cards without touch-recipe wrapper: {non_touch_cards}")

out_path = Path(r"d:\work\projects\Project-Atlas\book\export\analysis_output.txt")
out_path.write_text("\n".join(out), encoding="utf-8")
print(f"Wrote {out_path}")
print(f"Lines: {len(lines)}")
