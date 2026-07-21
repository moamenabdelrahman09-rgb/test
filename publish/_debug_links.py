import re
from pathlib import Path
from rebuild_diet_modern_calm import extract_recipe_links, wire_recipe_links

composed = Path("book/export/handbook-composed.html").read_text(encoding="utf-8")
diet = Path("book/export/Diet.html").read_text(encoding="utf-8")

links = extract_recipe_links(composed)
print("extracted days", len(links))
if links:
    first = next(iter(links))
    print("first day", first, links[first])

pat = r'<section class="meal-day[^"]*"[^>]*id="(p5-w\d\d-d\d\d)"'
print("composed day matches", len(re.findall(pat, composed)))
print("diet day matches", len(re.findall(pat, diet)))

# diet has id at end - try flexible id
pat2 = r'id="(p5-w\d\d-d\d\d)"'
diet_days = re.findall(
    r'(<section class="meal-day[\s\S]*?</section>)',
    diet,
)
print("diet sections", len(diet_days))
