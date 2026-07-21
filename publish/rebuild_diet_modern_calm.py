# -*- coding: utf-8 -*-
"""Rebuild Diet.html — Modern Calm theme, shopping lists, wired links."""
from __future__ import annotations

import html
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
DIET = BOOK / "export" / "Diet.html"
COMPOSED = BOOK / "export" / "handbook-composed.html"

SLOT_KEYS = {
    "الإفطار": "breakfast",
    "سناك صباحي": "morning-snack",
    "الغداء": "lunch",
    "سناك بعد الظهر": "afternoon-snack",
    "العشاء": "dinner",
    "سناك مسائي": "evening-snack",
}

CATEGORY_ORDER = [
    "بروتين",
    "ألبان",
    "خضار",
    "فواكه",
    "بقوليات",
    "حبوب ونشويات",
    "مكسرات ودهون",
    "توابل وصلصات",
    "مكملات ومشروبات",
    "أخرى",
]

PREFIX_CAT = {
    "CH": "بروتين",
    "TK": "بروتين",
    "BF": "بروتين",
    "FH": "بروتين",
    "FS": "بروتين",
    "SH": "بروتين",
    "EG": "بروتين",
    "LV": "بروتين",
    "PR": "بروتين",
    "BM": "بروتين",
    "DY": "ألبان",
    "VG": "خضار",
    "FR": "فواكه",
    "LG": "بقوليات",
    "RI": "حبوب ونشويات",
    "PO": "حبوب ونشويات",
    "NT": "مكسرات ودهون",
    "SD": "مكسرات ودهون",
    "OL": "مكسرات ودهون",
    "SP": "توابل وصلصات",
    "SA": "توابل وصلصات",
    "WH": "مكملات ومشروبات",
    "WT": "أخرى",
    "CO": "أخرى",
}


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def category_for_cal_id(cal_id: str | None) -> str:
    if not cal_id or cal_id == "calories-guide":
        return "أخرى"
    prefix = cal_id.split("-")[0] if "-" in cal_id else cal_id[:2]
    return PREFIX_CAT.get(prefix, "أخرى")


def extract_recipe_links_from_markdown() -> dict[str, dict[str, tuple[str, str]]]:
    """day_id -> slot -> (recipe_id, display_name) from plan markdown."""
    out: dict[str, dict[str, tuple[str, str]]] = {}
    slot_pat = re.compile(
        r"^##\s*\d+\.\s*(.+?)\s*—\s*`([A-Z]{2,5}-\d{3})`",
        re.M,
    )
    for w in range(1, 9):
        for d in range(1, 8):
            day_path = (
                BOOK
                / "part-05-8-week-program"
                / f"week-{w:02d}"
                / "days"
                / f"day-{d:02d}.md"
            )
            if not day_path.is_file():
                continue
            md = day_path.read_text(encoding="utf-8")
            id_m = re.search(r"`(p5-w\d\d-d\d\d)`", md)
            if not id_m:
                continue
            day_id = id_m.group(1)
            slots: dict[str, tuple[str, str]] = {}
            for sm in slot_pat.finditer(md):
                slot_name = sm.group(1).strip()
                rid = sm.group(2)
                slot_key = SLOT_KEYS.get(slot_name, slot_name)
                slots[slot_key] = (rid, rid)
            out[day_id] = slots
    return out


def extract_recipe_links(source: str) -> dict[str, dict[str, tuple[str, str]]]:
    """day_id -> slot -> (recipe_id, display_name)."""
    out: dict[str, dict[str, tuple[str, str]]] = {}
    for m in re.finditer(
        r'<section class="meal-day[^"]*"[^>]*id="(p5-w\d\d-d\d\d)"[\s\S]*?</section>',
        source,
    ):
        day_html = m.group(0)
        day_id = m.group(1)
        slots: dict[str, tuple[str, str]] = {}
        for sm in re.finditer(
            r'<article class="meal-slot[^"]*" data-slot="([^"]+)"[\s\S]*?'
            r'<p class="slot-meal"><a class="recipe-name-link" href="#recipe-([^"]+)">([^<]+)</a></p>',
            day_html,
        ):
            slots[sm.group(1)] = (sm.group(2), sm.group(3).strip())
        out[day_id] = slots
    return out


def parse_ingredients(day_html: str) -> list[tuple[str, float, str | None, str]]:
    items: list[tuple[str, float, str | None, str]] = []
    for m in re.finditer(
        r'<li><span class="ing-g num">([^<]+)</span>\s*·\s*'
        r'(?:<a class="ing-name" href="#([^"]+)">([^<]+)</a>|([^<]+))</li>',
        day_html,
    ):
        qty_s, cal_href, name_a, name_plain = m.groups()
        try:
            qty = float(qty_s.replace(",", "").strip())
        except ValueError:
            qty = 0.0
        name = (name_a or name_plain or "").strip()
        cal_id = None
        if cal_href and cal_href.startswith("cal-"):
            cal_id = cal_href[4:]
        elif cal_href == "calories-guide":
            cal_id = None
        items.append((name, qty, cal_id, cal_href or ""))
    return items


def aggregate_week_ingredients(days_html: list[str]) -> dict[str, dict[str, tuple[float, str | None, str]]]:
    """category -> key -> (total_g, cal_id, name)."""
    agg: dict[str, dict[str, tuple[float, str | None, str]]] = defaultdict(dict)
    for day_html in days_html:
        for name, qty, cal_id, href in parse_ingredients(day_html):
            key = f"cal:{cal_id}" if cal_id else f"name:{name}"
            cat = category_for_cal_id(cal_id)
            bucket = agg[cat]
            if key in bucket:
                total, cid, n = bucket[key]
                bucket[key] = (total + qty, cid or cal_id, n)
            else:
                bucket[key] = (qty, cal_id, name)
    return agg


def render_shopping_page(week: str, grouped: dict[str, dict[str, tuple[float, str | None, str]]]) -> str:
    wid = f"shopping-w{week}"
    parts = [
        f'<article class="chapter chapter-page shopping-list" data-component="chapter-page" '
        f'dir="rtl" id="{wid}">',
        '<header class="chapter-cover section-divider">',
        f'<h1 class="section-title">قائمة شراء · الأسبوع {week}</h1>',
        '<p class="subtitle">مكوّنات مجمّعة من أيام الأسبوع السبعة — بالجرام التقريبي.</p>',
        "</header>",
        '<div class="chapter-main">',
        '<p class="shopping-back"><a href="#section-meal-plan">← فهرس الأسابيع</a></p>',
    ]
    for cat in CATEGORY_ORDER:
        bucket = grouped.get(cat)
        if not bucket:
            continue
        parts.append(f'<h2 class="subsection-title">{esc(cat)}</h2>')
        parts.append('<ul class="shopping-items">')
        for _key, (total, cal_id, name) in sorted(bucket.items(), key=lambda x: x[1][2]):
            qty_label = f"~{int(round(total))} غ" if total >= 1 else f"~{total:g} غ"
            if cal_id:
                name_html = (
                    f'<span class="shop-name"><a href="#cal-{esc(cal_id)}">{esc(name)}</a></span>'
                )
            else:
                name_html = f'<span class="shop-name">{esc(name)}</span>'
            parts.append(
                f"<li>{name_html}<span class=\"shop-qty\">{esc(qty_label)}</span></li>"
            )
        parts.append("</ul>")
    parts.extend(["</div>", "</article>"])
    return "\n".join(parts)


def add_week_shop_buttons(weeks_grid_html: str) -> str:
    weeks_grid_html = re.sub(
        r'<a class="week-shop-link" href="#shopping-w\d\d">طلبات الأسبوع</a>',
        "",
        weeks_grid_html,
    )

    def repl(row: re.Match[str]) -> str:
        block = row.group(0)
        wm = re.search(r"الأسبوع\s+(\d+)", block)
        if not wm:
            return block
        week = wm.group(1)
        shop = (
            f'<a class="week-shop-link" href="#shopping-w{week}">طلبات الأسبوع</a>'
        )
        return block.replace("</div></div>", f"</div>{shop}</div>", 1)

    return re.sub(
        r'<div class="week-index-row">[\s\S]*?</div></div>',
        repl,
        weeks_grid_html,
    )


def wire_recipe_links(diet_html: str, links: dict[str, dict[str, tuple[str, str]]]) -> str:
    def day_repl(m: re.Match[str]) -> str:
        day_html = m.group(1)
        day_id = m.group(2)
        slot_map = links.get(day_id, {})

        def slot_repl(sm: re.Match[str]) -> str:
            slot_html = sm.group(1)
            slot = sm.group(2)
            if "recipe-name-link" in slot_html:
                return slot_html
            info = slot_map.get(slot)
            if not info:
                return slot_html
            rid, _rname = info
            meal_m = re.search(r'<p class="slot-meal">([^<]+)</p>', slot_html)
            if not meal_m:
                return slot_html
            name = meal_m.group(1).strip()
            linked = (
                f'<p class="slot-meal"><a class="recipe-name-link" '
                f'href="#recipe-{esc(rid)}">{esc(name)}</a></p>'
            )
            return slot_html.replace(meal_m.group(0), linked, 1)

        return re.sub(
            r'(<article class="meal-slot[^"]*" data-slot="([^"]+)"[\s\S]*?</article>)',
            slot_repl,
            day_html,
        )

    return re.sub(
        r'(<section class="meal-day[^"]*"[^>]*id="(p5-w\d\d-d\d\d)"[\s\S]*?</section>)',
        day_repl,
        diet_html,
    )


def strip_old_styles(html_text: str) -> str:
    html_text = re.sub(r'<style id="(?:touch-v1|replace-v2|v6-print-polish|v6-readability)[^"]*"[\s\S]*?</style>\s*', "", html_text)
    return html_text


def update_head(html_text: str) -> str:
    html_text = strip_old_styles(html_text)
    link = '<link href="../../styles/modern-calm-handbook.css" rel="stylesheet"/>'
    if "modern-calm-handbook.css" not in html_text:
        html_text = html_text.replace(
            '<link href="../../styles/book.css" rel="stylesheet"/>',
            '<link href="../../styles/book.css" rel="stylesheet"/>\n' + link,
        )
    html_text = re.sub(
        r'data-design="[^"]*"',
        'data-design="modern-calm"',
        html_text,
        count=1,
    )
    html_text = html_text.replace(
        'content="publish/compose.py — 4-section daily handbook" name="pipeline"',
        'content="publish/rebuild_diet_modern_calm.py — Modern Calm handbook" name="pipeline"',
    )
    return html_text


def update_cover(html_text: str) -> str:
    html_text = html_text.replace(
        'class="cover-page cover-with-art"',
        'class="cover-page cover-with-art cover-modern-calm"',
    )
    return html_text


def update_sections_and_toc(html_text: str) -> str:
    replacements = [
        ('id="section-basics"', 'id="section-basics"'),
        ("<span class=\"part-label\">القسم 1</span>\n<h1 class=\"section-title\">الأساسيات</h1>", "<span class=\"part-label\">القسم 1</span>\n<h1 class=\"section-title\">البداية السريعة</h1>"),
        ("<h1 class=\"section-title\">خطة 56 يومًا</h1>", "<h1 class=\"section-title\">خطة الأيام</h1>"),
        ("<span class=\"part-label\">القسم 2</span>", "<span class=\"part-label\">القسم 2</span>"),
        ("<h1 class=\"section-title\">مكتبة الوصفات اللايت</h1>", "<h1 class=\"section-title\">مكتبة الوصفات</h1>"),
        ("<h1 class=\"section-title\">دليل السعرات</h1>", "<h1 class=\"section-title\">دليل المكونات والبدائل</h1>"),
    ]
    for old, new in replacements:
        html_text = html_text.replace(old, new)

    toc_new = (
        '<ul class="toc-list">'
        '<li><a href="#section-basics">1 · البداية السريعة</a></li>'
        '<li><a href="#section-meal-plan">2 · خطة الأيام · فهرس الأسابيع</a></li>'
        '<li><a href="#section-recipes">3 · مكتبة الوصفات</a></li>'
        '<li><a href="#touch-1">↳ فطار لايت</a></li>'
        '<li><a href="#touch-2">↳ غدا وعشا لايت</a></li>'
        '<li><a href="#touch-3">↳ عصاير ومشروبات</a></li>'
        '<li><a href="#touch-6">↳ تتبيلات وصوصات</a></li>'
        '<li><a href="#touch-4">↳ حلويات لايت</a></li>'
        '<li><a href="#touch-5">↳ آيس كريم لايت</a></li>'
        '<li><a href="#calories-guide">4 · دليل المكونات والبدائل</a></li>'
        "</ul>"
    )
    html_text = re.sub(r'<ul class="toc-list">[\s\S]*?</ul>', toc_new, html_text, count=1)

    subtitle_meal = (
        "<p class=\"subtitle\">٨ أسابيع · ٥٦ يومًا — اضغط اليوم أو "
        "<strong>طلبات الأسبوع</strong> للانتقال مباشرة.</p>"
    )
    html_text = re.sub(
        r'<header class="chapter-cover section-divider weeks-plan-header">[\s\S]*?</header>',
        lambda m: re.sub(
            r"<p class=\"subtitle\">[^<]*</p>",
            subtitle_meal,
            m.group(0),
            count=1,
        ),
        html_text,
        count=1,
    )
    return html_text


def inject_shopping_lists(html_text: str) -> str:
    # Remove existing shopping pages if re-run
    html_text = re.sub(
        r'<article class="chapter chapter-page shopping-list"[^>]*id="shopping-w\d\d"[\s\S]*?</article>\s*',
        "",
        html_text,
    )

    weeks_grid_m = re.search(
        r'(<div class="chapter-main weeks-index-grid">)([\s\S]*?)(</div>\s*</article>)',
        html_text,
    )
    if weeks_grid_m:
        inner = add_week_shop_buttons(weeks_grid_m.group(2))
        html_text = (
            html_text[: weeks_grid_m.start(2)]
            + inner
            + html_text[weeks_grid_m.end(2) :]
        )

    for week in range(1, 9):
        w = f"{week:02d}"
        day_sections = re.findall(
            rf'(<section class="meal-day[^"]*"[^>]*data-week="{w}"[\s\S]*?</section>)',
            html_text,
        )
        grouped = aggregate_week_ingredients(day_sections)
        shop_html = render_shopping_page(w, grouped)

        anchor = rf'id="p5-w{w}-d07"'
        pos = html_text.find(anchor)
        if pos == -1:
            continue
        end = html_text.find("</section>", pos)
        if end == -1:
            continue
        insert_at = end + len("</section>")
        html_text = html_text[:insert_at] + "\n" + shop_html + html_text[insert_at:]

    return html_text


def main() -> None:
    diet = DIET.read_text(encoding="utf-8")
    composed = COMPOSED.read_text(encoding="utf-8")
    links = extract_recipe_links(composed)

    diet = update_head(diet)
    diet = update_cover(diet)
    diet = update_sections_and_toc(diet)
    diet = wire_recipe_links(diet, links)
    diet = inject_shopping_lists(diet)

    DIET.write_text(diet, encoding="utf-8")

    n_shop = len(re.findall(r'id="shopping-w\d\d"', diet))
    n_linked = len(re.findall(r'class="recipe-name-link"', diet))
    n_shop_btns = len(re.findall(r'class="week-shop-link"', diet))
    print(f"Wrote {DIET}")
    print(f"shopping_pages={n_shop} recipe_links={n_linked} week_shop_buttons={n_shop_btns}")


if __name__ == "__main__":
    main()
