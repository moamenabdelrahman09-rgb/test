# -*- coding: utf-8 -*-
"""Rebuild Diet.html with Modern Calm theme, shopping lists, and wired links."""
from __future__ import annotations

import html
import re
from collections import defaultdict
from pathlib import Path

from calories_guide import GROUPS
from compose import recipe_card_title
from names import recipe_display_name

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
HTML_PATH = BOOK / "export" / "Diet.html"

SLOT_ORDER = [
    "breakfast",
    "morning-snack",
    "lunch",
    "afternoon-snack",
    "dinner",
    "evening-snack",
]

SLOT_KEY_MAP = {
    "الإفطار": "breakfast",
    "الفطار": "breakfast",
    "سناك صباحي": "morning-snack",
    "الغداء": "lunch",
    "الغدا": "lunch",
    "سناك بعد الظهر": "afternoon-snack",
    "العشاء": "dinner",
    "العشا": "dinner",
    "سناك مسائي": "evening-snack",
}

ING_RE = re.compile(
    r'<span class="ing-g num">(\d+(?:\.\d+)?)</span>\s*·\s*'
    r'<a class="ing-name" href="#(cal-[A-Z]{2}\d{3}|calories-guide)"[^>]*>([^<]+)</a>'
)

DAY_SLOT_RE = re.compile(
    r"^##\s*\d+\.\s*(.+?)\s*—\s*`([A-Z]{2,5}-\d{3})`",
    re.M,
)

MEAL_DAY_RE = re.compile(
    r'(<section class="meal-day[^"]*"[^>]*id="(p5-w(\d{2})-d(\d{2}))"[^>]*>.*?</section>)',
    re.S,
)

WEEK_ROW_RE = re.compile(
    r'(<div class="week-index-row">'
    r'<h3 class="week-index-title">الأسبوع (\d{2})</h3>'
    r'<div class="week-day-links">.*?</div>)'
    r'(</div>)',
    re.S,
)

STYLE_BLOCK_RE = re.compile(r"<style id=\"[^\"]+\">.*?</style>\s*", re.S)

COVER_OLD_RE = re.compile(
    r'<section class="cover-page cover-with-art"[^>]*>.*?</section>',
    re.S,
)

COVER_NEW = """<section class="cover-page cover-modern-calm" data-component="cover-page" dir="rtl" id="fm-cover">
<div class="cover-modern-inner">
<h1 class="cover-title">دليل خسارة الدهون الذكي</h1>
<p class="cover-subtitle">خطة ٥٦ يوم · سعرات محسوبة · وصفات مصرية</p>
</div>
</section>"""

TOC_NEW = """<nav class="toc chapter-page" data-component="toc" dir="rtl" id="fm-toc">
<h1 class="section-title">المحتويات</h1>
<ul class="toc-list">
<li><a href="#section-quick-start">1 · البداية السريعة</a></li>
<li><a href="#section-meal-plan">2 · خطة الأيام · فهرس الأسابيع</a></li>
<li><a href="#section-recipes">3 · مكتبة الوصفات</a></li>
<li><a href="#calories-guide">4 · دليل المكونات والبدائل</a></li>
</ul>
</nav>"""

TOC_OLD_RE = re.compile(
    r'<nav class="toc chapter-page"[^>]*>.*?</nav>',
    re.S,
)

HEAD_LINK = '<link href="../../styles/modern-calm.css" rel="stylesheet"/>'


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def category_for_id(cal_id: str) -> str:
    if cal_id == "calories-guide" or not cal_id.startswith("cal-"):
        return "أخرى"
    prefix = cal_id[4:6]
    for title, prefixes in GROUPS:
        if prefix in prefixes:
            return title
    return "أخرى"


def load_day_recipes() -> dict[str, dict[str, str]]:
    """Map day_id -> {slot_key: recipe_id}."""
    out: dict[str, dict[str, str]] = {}
    for w in range(1, 9):
        for d in range(1, 8):
            path = BOOK / "part-05-8-week-program" / f"week-{w:02d}" / "days" / f"day-{d:02d}.md"
            if not path.is_file():
                continue
            md = path.read_text(encoding="utf-8")
            day_id = f"p5-w{w:02d}-d{d:02d}"
            slots: dict[str, str] = {}
            for m in DAY_SLOT_RE.finditer(md):
                slot_name = m.group(1).strip()
                rid = m.group(2).strip()
                key = SLOT_KEY_MAP.get(slot_name)
                if key:
                    slots[key] = rid
            out[day_id] = slots
    return out


def wire_meal_links(html_text: str, day_recipes: dict[str, dict[str, str]]) -> str:
    def fix_day(m: re.Match[str]) -> str:
        block = m.group(1)
        day_id = m.group(2)
        recipes = day_recipes.get(day_id, {})

        def fix_slot(sm: re.Match[str]) -> str:
            slot_block = sm.group(0)
            slot_key = sm.group(1)
            rid = recipes.get(slot_key)
            if not rid:
                return slot_block
            # Skip if already linked
            if 'class="recipe-name-link"' in slot_block:
                return slot_block
            meal_m = re.search(
                r'<p class="slot-meal">([^<]+)</p>',
                slot_block,
            )
            if not meal_m:
                return slot_block
            name = meal_m.group(1).strip()
            rname = recipe_card_title(rid) or recipe_display_name(rid) or name
            linked = (
                f'<p class="slot-meal">'
                f'<a class="recipe-name-link" href="#recipe-{esc(rid)}">{esc(rname)}</a>'
                f"</p>"
            )
            return slot_block.replace(meal_m.group(0), linked, 1)

        return re.sub(
            r'<article class="meal-slot meal-slot-row" data-slot="([^"]+)"[^>]*>.*?</article>',
            fix_slot,
            block,
            flags=re.S,
        )

    return MEAL_DAY_RE.sub(fix_day, html_text)


def aggregate_week_ingredients(html_text: str) -> dict[int, dict[str, tuple[str, float, str]]]:
    """week -> {cal_id: (name, total_grams, category)}"""
    weeks: dict[int, dict[str, tuple[str, float, str]]] = {
        w: {} for w in range(1, 9)
    }
    for m in MEAL_DAY_RE.finditer(html_text):
        week = int(m.group(3))
        block = m.group(1)
        for im in ING_RE.finditer(block):
            grams = float(im.group(1))
            cal_href = im.group(2)
            name = im.group(3).strip()
            cal_id = cal_href.replace("cal-", "") if cal_href.startswith("cal-") else cal_href
            key = cal_href
            cat = category_for_id(cal_href)
            bucket = weeks[week]
            if key in bucket:
                prev_name, prev_g, prev_cat = bucket[key]
                bucket[key] = (prev_name, prev_g + grams, prev_cat)
            else:
                bucket[key] = (name, grams, cat)
    return weeks


def render_shopping_page(week: int, items: dict[str, tuple[str, float, str]]) -> str:
    by_cat: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for _key, (name, grams, cat) in items.items():
        by_cat[cat].append((name, grams))

    cat_order = [t for t, _ in GROUPS] + ["أخرى"]
    groups: list[str] = []
    for cat in cat_order:
        rows = by_cat.get(cat)
        if not rows:
            continue
        rows.sort(key=lambda x: x[1], reverse=True)
        lis = []
        for name, grams in rows:
            qty = f"~{int(round(grams))} غ"
            lis.append(
                f'<li><span class="shop-name">{esc(name)}</span>'
                f'<span class="shop-qty">{esc(qty)}</span></li>'
            )
        groups.append(
            f'<section class="shopping-group">'
            f'<h2 class="shopping-cat">{esc(cat)}</h2>'
            f'<ul class="shopping-items">{"".join(lis)}</ul>'
            f"</section>"
        )

    return f"""
<article class="chapter chapter-page shopping-week-page" data-component="shopping-week" data-week="{week:02d}" dir="rtl" id="shopping-w{week:02d}">
<header class="chapter-cover section-divider">
<h1 class="section-title">قائمة شراء · الأسبوع {week:02d}</h1>
<p class="subtitle">مكوّنات مجمّعة من أيام الأسبوع السبعة — الكميات بالجرام تقريبًا.</p>
</header>
<div class="chapter-main">
<p class="shopping-back"><a href="#section-meal-plan">← فهرس الأسابيع</a></p>
<div class="shopping-groups">
{"".join(groups)}
</div>
</div>
</article>"""


def insert_shopping_pages(html_text: str, week_items: dict[int, dict[str, tuple[str, float, str]]]) -> str:
    """Insert shopping page after last day of each week."""
    for w in range(8, 0, -1):
        last_day_id = f"p5-w{w:02d}-d07"
        shop_html = render_shopping_page(w, week_items[w])
        # Remove existing shopping page if re-running
        html_text = re.sub(
            rf'<article class="chapter chapter-page shopping-week-page"[^>]*id="shopping-w{w:02d}"[^>]*>.*?</article>\s*',
            "",
            html_text,
            flags=re.S,
        )
        marker = f'</section>\n<section class="meal-day'
        last_pos = html_text.find(f'id="{last_day_id}"')
        if last_pos == -1:
            continue
        # Find end of that section
        end_tag = "</section>"
        end_pos = html_text.find(end_tag, last_pos)
        if end_pos == -1:
            continue
        insert_at = end_pos + len(end_tag)
        html_text = html_text[:insert_at] + "\n" + shop_html + html_text[insert_at:]
    return html_text


def add_week_shopping_buttons(html_text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        week = m.group(2)
        return (
            f'{m.group(1)}'
            f'<a class="week-shopping-btn" href="#shopping-w{week}">طلبات الأسبوع</a>'
            f"{m.group(3)}"
        )

    return WEEK_ROW_RE.sub(repl, html_text)


def update_sections(html_text: str) -> str:
    html_text = html_text.replace('id="section-basics"', 'id="section-quick-start"')
    html_text = html_text.replace(
        "<h1 class=\"section-title\">الأساسيات</h1>",
        "<h1 class=\"section-title\">البداية السريعة</h1>",
    )
    html_text = html_text.replace(
        "<p class=\"subtitle\">كل اللي محتاجه عشان تبدأ — من غير كلام كتير ولا تعقيد.</p>",
        "<p class=\"subtitle\">أهدافك اليومية وطريقة استخدام الدليل — باختصار.</p>",
    )
    html_text = html_text.replace(
        "<h1 class=\"section-title\">خطة 56 يومًا</h1>",
        "<h1 class=\"section-title\">خطة الأيام</h1>",
    )
    html_text = html_text.replace(
        "<p class=\"subtitle\">كل يوم: فطار · سناك · غدا · سناك · عشاء — مع السعرات وروابط الوصفات. · ٨ أسابيع · ٥٦ يومًا — اضغط اليوم للانتقال مباشرة.</p>",
        "<p class=\"subtitle\">٨ أسابيع · ٥٦ يومًا — اضغط اليوم أو «طلبات الأسبوع» للانتقال مباشرة.</p>",
    )
    html_text = html_text.replace(
        "<h1 class=\"section-title\">مكتبة الوصفات اللايت</h1>",
        "<h1 class=\"section-title\">مكتبة الوصفات</h1>",
    )
    html_text = html_text.replace(
        "<h1 class=\"section-title\">دليل السعرات</h1>",
        "<h1 class=\"section-title\">دليل المكونات والبدائل</h1>",
    )
    html_text = html_text.replace(
        'href="#section-basics"',
        'href="#section-quick-start"',
    )
    return html_text


def clean_head(html_text: str) -> str:
    html_text = STYLE_BLOCK_RE.sub("", html_text)
    if HEAD_LINK not in html_text:
        html_text = html_text.replace(
            '<link href="../../styles/book.css" rel="stylesheet"/>',
            '<link href="../../styles/book.css" rel="stylesheet"/>\n' + HEAD_LINK,
        )
    html_text = re.sub(
        r'<meta content="publish/compose\.py[^"]*" name="pipeline"/>',
        '<meta content="publish/build_diet_modern.py — Modern Calm handbook" name="pipeline"/>',
        html_text,
    )
    return html_text


def update_body_tag(html_text: str) -> str:
    html_text = re.sub(
        r'<body class="book composed-manuscript digital-handbook"([^>]*)>',
        r'<body class="book composed-manuscript digital-handbook modern-calm"\1 data-design="modern-calm">',
        html_text,
        count=1,
    )
    # Avoid duplicate data-design
    html_text = re.sub(r'data-design="[^"]*"\s*data-design="modern-calm"', 'data-design="modern-calm"', html_text)
    if 'data-design="modern-calm"' not in html_text:
        html_text = html_text.replace(
            '<body class="book composed-manuscript digital-handbook modern-calm"',
            '<body class="book composed-manuscript digital-handbook modern-calm" data-design="modern-calm"',
            1,
        )
    return html_text


def main() -> None:
    if not HTML_PATH.is_file():
        raise SystemExit(f"Missing {HTML_PATH}")

    text = HTML_PATH.read_text(encoding="utf-8")
    day_recipes = load_day_recipes()

    text = clean_head(text)
    text = COVER_OLD_RE.sub(COVER_NEW, text)
    text = TOC_OLD_RE.sub(TOC_NEW, text)
    text = update_sections(text)
    text = wire_meal_links(text, day_recipes)
    text = add_week_shopping_buttons(text)

    week_items = aggregate_week_ingredients(text)
    text = insert_shopping_pages(text, week_items)
    text = update_body_tag(text)

    HTML_PATH.write_text(text, encoding="utf-8")

    n_days = len(re.findall(r'data-component="meal-day"', text))
    n_shop = len(re.findall(r'id="shopping-w\d{2}"', text))
    n_links = len(re.findall(r'class="recipe-name-link"', text))
    n_btns = len(re.findall(r'class="week-shopping-btn"', text))
    print(f"Wrote {HTML_PATH}")
    print(f"days={n_days} shopping={n_shop} recipe-links={n_links} shop-btns={n_btns}")


if __name__ == "__main__":
    main()
