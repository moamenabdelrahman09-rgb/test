# -*- coding: utf-8 -*-
"""Rebuild Diet.html to locked Forest Mist handbook decisions.

Locked:
- Theme Forest Mist (#2F6B4F) for all sections
- Day title: الأسبوع X · اليوم Y
- Compact horizontal macros (kcal / protein / carbs / fat)
- No date, motto box, goals/water/notes sidebar
- 4 sections; 56 days; weekly shopping from day ingredients
- Recipe library from book/recipe-library/ copied as-is (243)
"""
from __future__ import annotations

import html
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIET = ROOT / "book" / "export" / "Diet.html"
RECIPE_LIB = ROOT / "book" / "recipe-library"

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

SLOT_META = {
    "breakfast": ("فطور", "8:00 ص"),
    "morning-snack": ("سناك", "11:00 ص"),
    "lunch": ("غدا", "2:00 م"),
    "afternoon-snack": ("سناك", "5:00 م"),
    "dinner": ("عشا", "7:00 م"),
    "evening-snack": ("سناك", "9:00 م"),
}

SLOT_ORDER = [
    "breakfast",
    "morning-snack",
    "lunch",
    "afternoon-snack",
    "dinner",
    "evening-snack",
]

LIBRARY_FILES = [
    ("breakfast_light_recipes_ar.md", "فطار", "lib-brk", "touch-1"),
    ("chicken_light_recipes_ar.md", "فراخ", "lib-chk", "touch-2a"),
    ("pasta_light_recipe_library_ar.md", "مكرونة", "lib-pst", "touch-2b"),
    ("rice_oriental_light_recipe_library_ar.md", "أرز وشرقي", "lib-ric", "touch-2c"),
    ("meat_recipe_library_light_ar.md", "لحوم", "lib-meat", "touch-2d"),
    ("sandwiches_fast_food_light_ar_detailed.md", "ساندوتشات", "lib-snd", "touch-2e"),
    ("soups_salads_sauces_light_ar_FULL.md", "شوربات/سلطات/صوصات", "lib-sps", "touch-2f"),
    ("desserts_light_ar_FULL.md", "حلويات", "lib-dst", "touch-4"),
    ("juices_smoothies_icecream_light_ar_FULL.md", "عصاير/سموذي/آيس كريم", "lib-jsi", "touch-3"),
    ("marinades_library_ar_FULL.md", "تتبيلات", "lib-mar", "touch-6"),
]

DAY_FOOTER = "الالتزام اليومي بالاختيارات الصحية هو سر الوصول لأفضل نسخة من نفسك"
DAY_TAGLINE = "أكل صحي، حياة أفضل"


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def category_for_cal_id(cal_id: str | None) -> str:
    if not cal_id:
        return "أخرى"
    prefix = cal_id.split("-")[0] if "-" in cal_id else cal_id[:2]
    return PREFIX_CAT.get(prefix, "أخرى")


def normalize_name(s: str, strip_noise: bool = True) -> str:
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    s = re.sub(r"[^\w\u0600-\u06ff]+", "", s, flags=re.UNICODE)
    if strip_noise:
        for noise in (
            "لايت",
            "خفيف",
            "الخفيف",
            "مصرية",
            "مصري",
            "موزون",
            "موزونه",
            "موزونين",
            "بالجرام",
            "محسوبه",
            "محسوبة",
            "للشغل",
            "علبه",
            "علبة",
            "فيالايرفراير",
        ):
            s = s.replace(noise, "")
    return s


# Explicit day-meal → library recipe wiring for common plan names.
MEAL_ALIASES = {
    "فول مدمس بالبيض": "lib-brk-002",
    "فول مدمس": "lib-brk-001",
    "طعمية": "lib-brk-004",
    "شكشوكة بيض بالطماطم مع فراخ": "lib-brk-005",
    "أومليت جبنة قريش": "lib-brk-012",
    "جبن قريش وخيار": "lib-brk-010",
    "جبنة قريش بالخيار والزعتر": "lib-brk-010",
    "خيار بالجبنة القريش": "lib-brk-010",
    "بيض بالطماطم": "lib-brk-005",
    "بيض بالطماطم على عيش": "lib-brk-005",
    "شيش طاووق": "lib-chk-002",
    "شاورما فراخ": "lib-chk-003",
    "ملوخية بالفراخ": "lib-ric-010",
    "محشي كوسة": "lib-ric-018",
    "شوربة عدس": "lib-sps-001",
}


def best_recipe_match(name: str, link_map: dict[str, str]) -> str | None:
    if not name:
        return None
    if name in MEAL_ALIASES:
        return MEAL_ALIASES[name]
    key = normalize_name(name)
    key_full = normalize_name(name, strip_noise=False)
    if key in link_map:
        return link_map[key]
    if key_full in link_map:
        return link_map[key_full]
    candidates: list[tuple[int, str]] = []
    for rk, rid in link_map.items():
        if not rk or not key:
            continue
        if key == rk:
            return rid
        if len(key) >= 8 and (key in rk or rk in key):
            score = min(len(key), len(rk))
            # Prefer closer length ratios to avoid marinade/short collisions
            ratio = score / max(len(key), len(rk))
            candidates.append((int(score * ratio * 100), rid))
    if not candidates:
        return None
    candidates.sort(key=lambda x: -x[0])
    if candidates[0][0] < 500:
        return None
    return candidates[0][1]


def parse_macros(day_html: str) -> dict[str, str]:
    out = {"kcal": "—", "p": "—", "c": "—", "f": "—"}
    m = re.search(
        r'class="dmc dmc-kcal"><strong class="num">([^<]+)</strong>',
        day_html,
    )
    if m:
        out["kcal"] = m.group(1).strip()
    m = re.search(
        r'class="dmc dmc-p"><strong class="num">([^<]+)</strong>',
        day_html,
    )
    if m:
        out["p"] = m.group(1).strip()
    m = re.search(
        r'class="dmc dmc-c"><strong class="num">([^<]+)</strong>',
        day_html,
    )
    if m:
        out["c"] = m.group(1).strip()
    m = re.search(
        r'class="dmc dmc-f"><strong class="num">([^<]+)</strong>',
        day_html,
    )
    if m:
        out["f"] = m.group(1).strip()
    # fallback: older compact text form
    if out["kcal"] == "—":
        m = re.search(r"(\d+)\s*سعرة", day_html)
        if m:
            out["kcal"] = m.group(1)
    return out


def extract_slots(day_html: str) -> list[dict]:
    slots: list[dict] = []
    for m in re.finditer(
        r'<article class="meal-slot[^"]*" data-slot="([^"]+)"([\s\S]*?)</article>',
        day_html,
    ):
        slot = m.group(1)
        body = m.group(2)
        meal_m = re.search(
            r'<p class="slot-meal">(?:<a class="recipe-name-link" href="#recipe-([^"]+)">([^<]+)</a>|([^<]+))</p>',
            body,
        )
        rid = ""
        name = ""
        if meal_m:
            rid = (meal_m.group(1) or "").strip()
            name = (meal_m.group(2) or meal_m.group(3) or "").strip()
        macros_m = re.search(r'<p class="slot-macros">([\s\S]*?)</p>', body)
        practical_m = re.search(r'<p class="slot-practical">([\s\S]*?)</p>', body)
        alt_m = re.search(r'<p class="meta alt">([\s\S]*?)</p>', body)
        ings_m = re.search(r'(<aside[^>]*class="slot-ings"[\s\S]*?</aside>)', body)
        tip = ""
        if practical_m:
            tip = re.sub(r"<[^>]+>", "", practical_m.group(1)).strip()
        elif macros_m:
            tip = re.sub(r"<[^>]+>", "", macros_m.group(1)).strip()
        slots.append(
            {
                "slot": slot,
                "rid": rid,
                "name": name,
                "macros_html": macros_m.group(1).strip() if macros_m else "",
                "practical": practical_m.group(1).strip() if practical_m else "",
                "alt_html": alt_m.group(1).strip() if alt_m else "",
                "ings_html": ings_m.group(1) if ings_m else "",
                "tip": tip or "وزّن المكونات بالجرام واتبع الحصص المكتوبة.",
            }
        )
    # stable order
    by_key = {s["slot"]: s for s in slots}
    ordered = [by_key[k] for k in SLOT_ORDER if k in by_key]
    ordered.extend(s for s in slots if s["slot"] not in SLOT_ORDER)
    return ordered


def render_day(week: int, day: int, day_id: str, day_html: str, link_map: dict[str, str]) -> str:
    macros = parse_macros(day_html)
    slots = extract_slots(day_html)
    title = f"الأسبوع {week} · اليوم {day}"
    parts = [
        f'<section class="meal-day forest-day" data-component="meal-day" '
        f'data-day="{day:02d}" data-week="{week:02d}" dir="rtl" id="{day_id}">',
        '<header class="day-header">',
        f'<h2 class="day-title"><span class="leaf" aria-hidden="true"></span>'
        f"{esc(title)}"
        f'<span class="leaf" aria-hidden="true"></span></h2>',
        f'<p class="day-tagline">{esc(DAY_TAGLINE)}</p>',
        '<div aria-label="إجمالي اليوم" class="day-macros">',
        f'<div class="macro"><strong>{esc(macros["kcal"])}</strong><span>سعرات حرارية</span></div>',
        f'<div class="macro"><strong>{esc(macros["p"])} جم</strong><span>بروتين</span></div>',
        f'<div class="macro"><strong>{esc(macros["c"])} جم</strong><span>كاربوهيدرات</span></div>',
        f'<div class="macro"><strong>{esc(macros["f"])} جم</strong><span>دهون</span></div>',
        "</div>",
        "</header>",
        '<div class="day-timeline">',
    ]
    for s in slots:
        label, clock = SLOT_META.get(s["slot"], (s["slot"], ""))
        lib_id = best_recipe_match(s["name"], link_map)
        if lib_id:
            meal_html = (
                f'<p class="slot-meal"><a class="recipe-name-link" href="#recipe-{esc(lib_id)}">'
                f'{esc(s["name"])}</a></p>'
            )
        else:
            # Keep meal name; avoid broken legacy recipe anchors after library import.
            meal_html = f'<p class="slot-meal">{esc(s["name"])}</p>'

        parts.append(f'<article class="meal-card" data-slot="{esc(s["slot"])}">')
        parts.append('<div class="meal-card-top">')
        parts.append(
            f'<div class="slot-time"><span class="slot-label">{esc(label)}</span>'
            f'<span class="slot-clock">{esc(clock)}</span></div>'
        )
        parts.append('<div class="meal-main">')
        parts.append(meal_html)
        if s["macros_html"]:
            parts.append(f'<p class="slot-macros">{s["macros_html"]}</p>')
        if s["practical"]:
            parts.append(f'<p class="slot-practical">{s["practical"]}</p>')
        if s["alt_html"]:
            alt = s["alt_html"]

            def alt_repl(am: re.Match[str]) -> str:
                txt = am.group(2)
                lib = best_recipe_match(txt, link_map)
                if lib:
                    return f'<a href="#recipe-{esc(lib)}">{esc(txt)}</a>'
                return esc(txt)

            alt = re.sub(
                r'<a href="#recipe-([^"]+)">([^<]+)</a>',
                alt_repl,
                alt,
            )
            parts.append(f'<p class="meta alt">{alt}</p>')
        parts.append("</div></div>")
        if s["ings_html"]:
            # ensure quantities show with جم via CSS; keep source list
            parts.append(s["ings_html"])
        parts.append(f'<p class="meal-card-foot">{esc(s["tip"])}</p>')
        parts.append("</article>")
    parts.append("</div>")
    parts.append(f'<footer class="day-footer-bar">{esc(DAY_FOOTER)}</footer>')
    parts.append("</section>")
    return "\n".join(parts)


def parse_ingredients(day_html: str) -> list[tuple[str, float, str | None]]:
    items: list[tuple[str, float, str | None]] = []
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
        items.append((name, qty, cal_id))
    return items


def aggregate_week(days_html: list[str]) -> dict[str, dict[str, tuple[float, str | None, str]]]:
    agg: dict[str, dict[str, tuple[float, str | None, str]]] = defaultdict(dict)
    for day_html in days_html:
        for name, qty, cal_id in parse_ingredients(day_html):
            key = f"cal:{cal_id}" if cal_id else f"name:{name}"
            cat = category_for_cal_id(cal_id)
            bucket = agg[cat]
            if key in bucket:
                total, cid, n = bucket[key]
                bucket[key] = (total + qty, cid or cal_id, n)
            else:
                bucket[key] = (qty, cal_id, name)
    return agg


def render_shopping(week: int, grouped: dict[str, dict[str, tuple[float, str | None, str]]]) -> str:
    wid = f"shopping-w{week:02d}"
    parts = [
        f'<article class="chapter chapter-page shopping-list forest-shop" '
        f'data-component="chapter-page" dir="rtl" id="{wid}">',
        '<header class="chapter-cover section-divider">',
        f'<h1 class="section-title">قائمة شراء · الأسبوع {week:02d}</h1>',
        '<p class="subtitle">مجمّعة من أيام الأسبوع السبعة</p>',
        "</header>",
        '<div class="chapter-main">',
        '<p class="shopping-back"><a href="#section-meal-plan">رجوع لفهرس الأسابيع ›</a></p>',
    ]
    for cat in CATEGORY_ORDER:
        bucket = grouped.get(cat)
        if not bucket:
            continue
        parts.append('<section class="shop-cat">')
        parts.append(f'<h2 class="shop-cat-title">{esc(cat)}</h2>')
        parts.append('<ul class="shopping-items">')
        for _key, (total, cal_id, name) in sorted(bucket.items(), key=lambda x: x[1][2]):
            qty_label = f"{int(round(total))} غ" if total >= 1 else f"{total:g} غ"
            if cal_id:
                name_html = f'<span class="shop-name"><a href="#cal-{esc(cal_id)}">{esc(name)}</a></span>'
            else:
                name_html = f'<span class="shop-name">{esc(name)}</span>'
            parts.append(
                "<li>"
                '<span class="shop-check" aria-hidden="true"></span>'
                f"{name_html}"
                f'<span class="shop-qty">{esc(qty_label)}</span>'
                "</li>"
            )
        parts.append("</ul></section>")
    parts.extend(["</div>", "</article>"])
    return "\n".join(parts)


def split_recipes(md: str) -> list[tuple[str, str]]:
    """Return list of (title, body) from a library markdown file."""
    parts = re.split(r"(?m)^##\s+(\d+[.)]\s*.+)$", md)
    # parts[0]=preamble, then pairs title, body
    out: list[tuple[str, str]] = []
    i = 1
    while i + 1 < len(parts):
        title = re.sub(r"^\d+[.)]\s*", "", parts[i]).strip()
        body = parts[i + 1].strip()
        out.append((title, body))
        i += 2
    return out


def md_inline(text: str) -> str:
    text = esc(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return text


def extract_section(body: str, headers: list[str]) -> str | None:
    for h in headers:
        m = re.search(
            rf"(?ms)^###\s*{re.escape(h)}\s*\n(.*?)(?=^###\s|\Z)",
            body,
        )
        if m:
            return m.group(1).strip()
    return None


def bullets_to_lis(block: str) -> list[str]:
    items = []
    for line in block.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif re.match(r"^\d+\.\s+", line):
            items.append(re.sub(r"^\d+\.\s+", "", line).strip())
    return items


def parse_meta_kv(body: str) -> dict[str, str]:
    meta = {}
    for m in re.finditer(r"(?m)^\*\*(.+?):\*\*\s*(.+)$", body):
        meta[m.group(1).strip()] = m.group(2).strip()
    return meta


def parse_nutrition(block: str | None) -> dict[str, str]:
    out: dict[str, str] = {}
    if not block:
        return out
    for line in block.splitlines():
        line = line.strip().lstrip("- ").strip()
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def render_recipe_card(
    recipe_id: str,
    category: str,
    title: str,
    body: str,
) -> str:
    meta = parse_meta_kv(body)
    ings = extract_section(body, ["المكونات"])
    spices = extract_section(body, ["البهارات", "البهارات / النكهات"])
    steps = extract_section(
        body,
        ["طريقة التحضير", "طريقة التحضير بالتفصيل"],
    )
    notes = extract_section(body, ["ملاحظات نجاح الوصفة"])
    nutrition = parse_nutrition(
        extract_section(body, ["القيم الغذائية التقريبية"])
    )

    parts = [
        f'<article class="recipe-card forest-recipe touch-recipe" '
        f'data-component="recipe-card" data-recipe-id="{esc(recipe_id)}" '
        f'dir="rtl" id="recipe-{esc(recipe_id)}">',
        '<div class="body">',
        f'<p class="touch-category">{esc(category)}</p>',
        f'<h3 class="recipe-title">{esc(title)}</h3>',
    ]
    meta_bits = []
    for key in ("التصنيف", "عدد الحصص", "الكمية"):
        if key in meta:
            meta_bits.append(f"{key}: {meta[key]}")
    if meta_bits:
        parts.append(f'<p class="recipe-meta-line">{esc(" · ".join(meta_bits))}</p>')

    if nutrition:
        chips = []
        mapping = [
            ("السعرات", "سعرات"),
            ("البروتين", "بروتين"),
            ("الكربوهيدرات", "كارب"),
            ("الدهون", "دهون"),
        ]
        for src, label in mapping:
            for k, v in nutrition.items():
                if src in k:
                    chips.append(f"<span>{label} <strong>{esc(v)}</strong></span>")
                    break
        if chips:
            parts.append('<div class="macro-strip">' + "".join(chips) + "</div>")
        else:
            # freeform nutrition lines
            lines = "".join(
                f"<span>{esc(k)}: <strong>{esc(v)}</strong></span>"
                for k, v in nutrition.items()
            )
            if lines:
                parts.append(f'<div class="macro-strip">{lines}</div>')

    if ings:
        parts.append("<h4>المكونات</h4>")
        parts.append('<ul class="ingredient-lines">')
        for item in bullets_to_lis(ings):
            parts.append(f"<li>{md_inline(item)}</li>")
        parts.append("</ul>")

    if spices:
        parts.append("<h4>البهارات</h4>")
        parts.append('<ul class="spice-lines">')
        for item in bullets_to_lis(spices):
            parts.append(f"<li>{md_inline(item)}</li>")
        parts.append("</ul>")

    if steps:
        parts.append("<h4>طريقة التحضير</h4>")
        parts.append('<ol class="steps-detailed">')
        for item in bullets_to_lis(steps):
            parts.append(f"<li>{md_inline(item)}</li>")
        # if no numbered list matched, dump paragraphs
        if not bullets_to_lis(steps):
            for para in [p.strip() for p in steps.splitlines() if p.strip()]:
                parts.append(f"<li>{md_inline(para)}</li>")
        parts.append("</ol>")

    if notes:
        note_items = bullets_to_lis(notes) or [
            p.strip() for p in notes.splitlines() if p.strip()
        ]
        parts.append('<div class="recipe-notes">')
        parts.append("<strong>ملاحظات:</strong>")
        parts.append("<ul>")
        for item in note_items:
            parts.append(f"<li>{md_inline(item)}</li>")
        parts.append("</ul></div>")

    parts.extend(["</div>", "</article>"])
    return "\n".join(parts)


def load_library() -> tuple[str, dict[str, str], int]:
    """Return (recipes_html, name->id map, count)."""
    link_map: dict[str, str] = {}
    sections: list[str] = []
    count = 0

    index_links = []
    for filename, cat_label, _prefix, touch_id in LIBRARY_FILES:
        index_links.append(f'<li><a href="#{touch_id}">{esc(cat_label)}</a></li>')

    header = f"""<article class="chapter chapter-page" data-component="chapter-page" dir="rtl" id="section-recipes">
<header class="chapter-cover section-divider recipes-plan-header">
<span class="part-label">القسم 3</span>
<h1 class="section-title">مكتبة الوصفات</h1>
<p class="subtitle">243 وصفة من مكتبة الدليل — المقادير وطريقة التحضير كما هي في المصدر.</p>
</header>
<div class="chapter-main">
<ul class="toc-list">{"".join(index_links)}</ul>
<aside class="tip-box"><span class="tip-label">ملاحظة</span>
<p>القيم الغذائية تقريبية عند وجودها. الجرام هو الأساس في الحساب.</p>
</aside>
</div>
</article>
"""
    sections.append(header)

    for filename, cat_label, prefix, touch_id in LIBRARY_FILES:
        path = RECIPE_LIB / filename
        md = path.read_text(encoding="utf-8")
        recipes = split_recipes(md)
        sections.append(
            f'<section class="touch-category-section" dir="rtl" id="{touch_id}">'
            f'<header class="touch-category-header">'
            f"<h2>{esc(cat_label)}</h2>"
            f"<p>{len(recipes)} وصفة — من <code>{esc(filename)}</code></p>"
            f"</header>"
        )
        for i, (title, body) in enumerate(recipes, start=1):
            rid = f"{prefix}-{i:03d}"
            sections.append(render_recipe_card(rid, cat_label, title, body))
            for key in (
                normalize_name(title),
                normalize_name(title, strip_noise=False),
            ):
                if key and key not in link_map:
                    link_map[key] = rid
            count += 1
        sections.append("</section>")

    return "\n".join(sections), link_map, count


def ensure_week_shop_buttons(html_text: str) -> str:
    # strip existing buttons then re-add one per row
    html_text = re.sub(
        r'<a class="week-shop-link" href="#shopping-w\d\d">[^<]*</a>',
        "",
        html_text,
    )

    def row_repl(m: re.Match[str]) -> str:
        block = m.group(0)
        wm = re.search(r"الأسبوع\s+(\d+)", block)
        if not wm:
            return block
        week = int(wm.group(1))
        shop = (
            f'<a class="week-shop-link" href="#shopping-w{week:02d}">طلبات الأسبوع</a>'
        )
        if block.endswith("</div>"):
            # week-index-row closes with </div>
            return block[:-6] + shop + "</div>"
        return block + shop

    return re.sub(
        r'<div class="week-index-row">[\s\S]*?</div>',
        row_repl,
        html_text,
    )


def update_head(html_text: str) -> str:
    html_text = re.sub(
        r'<meta content="[^"]*" name="pipeline"/>',
        '<meta content="publish/rebuild_forest_mist.py — Forest Mist handbook" name="pipeline"/>',
        html_text,
        count=1,
    )
    # normalize stylesheets
    html_text = re.sub(
        r'<link href="[^"]+\.css" rel="stylesheet"/>\s*',
        "",
        html_text,
    )
    html_text = html_text.replace(
        "</head>",
        '<link href="../../styles/book.css" rel="stylesheet"/>\n'
        '<link href="../../styles/forest-mist.css" rel="stylesheet"/>\n'
        "</head>",
        1,
    )
    html_text = re.sub(
        r"<body[^>]*>",
        '<body class="book composed-manuscript digital-handbook" '
        'data-density="compact" data-design="forest-mist" data-phase="digital">',
        html_text,
        count=1,
    )
    # cover class
    html_text = html_text.replace("cover-modern-calm", "cover-forest")
    return html_text


def update_toc(html_text: str) -> str:
    toc = """<nav class="toc chapter-page" data-component="toc" dir="rtl" id="fm-toc">
<h1 class="section-title">المحتويات</h1>
<ul class="toc-list">
<li><a href="#section-quick-start">1 · البداية السريعة</a></li>
<li><a href="#section-meal-plan">2 · خطة الأيام · فهرس الأسابيع</a></li>
<li><a href="#section-recipes">3 · مكتبة الوصفات</a></li>
<li><a href="#calories-guide">4 · دليل المكونات والبدائل</a></li>
</ul>
</nav>"""
    return re.sub(
        r'<nav class="toc chapter-page"[\s\S]*?</nav>',
        toc,
        html_text,
        count=1,
    )


def replace_days(html_text: str, link_map: dict[str, str]) -> str:
    def day_repl(m: re.Match[str]) -> str:
        day_html = m.group(0)
        day_id = m.group(1)
        week = int(m.group(2))
        day = int(m.group(3))
        return render_day(week, day, day_id, day_html, link_map)

    return re.sub(
        r'<section class="meal-day[^"]*"[^>]*id="(p5-w(\d{2})-d(\d{2}))"[\s\S]*?</section>',
        day_repl,
        html_text,
    )


def replace_shopping(html_text: str) -> str:
    # remove all existing shopping pages (legacy + rebuild)
    html_text = re.sub(
        r'<article class="chapter chapter-page shopping-(?:list|week-page)"[^>]*id="shopping-w\d\d"[\s\S]*?</article>\s*',
        "",
        html_text,
    )
    html_text = ensure_week_shop_buttons(html_text)

    for week in range(1, 9):
        days = re.findall(
            rf'(<section class="meal-day[^"]*"[^>]*data-week="{week:02d}"[\s\S]*?</section>)',
            html_text,
        )
        grouped = aggregate_week(days)
        shop_html = render_shopping(week, grouped)
        anchor = f'id="p5-w{week:02d}-d07"'
        pos = html_text.find(anchor)
        if pos == -1:
            continue
        end = html_text.find("</section>", pos)
        if end == -1:
            continue
        insert_at = end + len("</section>")
        html_text = html_text[:insert_at] + "\n" + shop_html + "\n" + html_text[insert_at:]
    return html_text


def replace_recipes(html_text: str, recipes_html: str) -> str:
    start = html_text.find('id="section-recipes"')
    if start == -1:
        raise SystemExit("section-recipes not found")
    # rewind to article/section start
    start = html_text.rfind("<article", 0, start)
    end = html_text.find('id="calories-guide"')
    if end == -1:
        raise SystemExit("calories-guide not found")
    end = html_text.rfind("<article", 0, end)
    return html_text[:start] + recipes_html + "\n" + html_text[end:]


def polish_meal_plan_header(html_text: str) -> str:
    html_text = re.sub(
        r'(<article class="chapter chapter-page weeks-index[^"]*"[^>]*id="section-meal-plan"[\s\S]*?<h1 class="section-title">)[^<]+',
        r"\1خطة الأيام",
        html_text,
        count=1,
    )
    html_text = re.sub(
        r'(id="section-meal-plan"[\s\S]*?<p class="subtitle">)[^<]+',
        r"\1٨ أسابيع · ٥٦ يومًا — اضغط اليوم أو طلبات الأسبوع للانتقال مباشرة.",
        html_text,
        count=1,
    )
    return html_text


def main() -> None:
    import subprocess

    # Always rebuild from the trimmed repo snapshot of Diet.html
    raw = subprocess.check_output(
        ["git", "show", "origin/main:book/export/Diet.html"],
        cwd=ROOT,
    )
    source_path = ROOT / "book" / "export" / "Diet.source.html"
    source_path.write_text(raw.decode("utf-8"), encoding="utf-8")
    diet = source_path.read_text(encoding="utf-8")

    recipes_html, link_map, n_recipes = load_library()

    diet = update_head(diet)
    diet = update_toc(diet)
    diet = polish_meal_plan_header(diet)
    diet = replace_recipes(diet, recipes_html)
    diet = replace_days(diet, link_map)
    diet = replace_shopping(diet)

    DIET.write_text(diet, encoding="utf-8")

    n_days = len(re.findall(r'id="p5-w\d\d-d\d\d"', diet))
    n_shop = len(set(re.findall(r'id="(shopping-w\d\d)"', diet)))
    n_shop_raw = len(re.findall(r'id="shopping-w\d\d"', diet))
    n_cards = len(re.findall(r'class="recipe-card', diet))
    n_links = len(re.findall(r'class="recipe-name-link"', diet))
    n_titles = len(re.findall(r"الأسبوع \d+ · اليوم \d+", diet))
    print(f"Wrote {DIET}")
    print(
        f"days={n_days} shopping_unique={n_shop} shopping_raw={n_shop_raw} "
        f"recipes={n_recipes} cards={n_cards} meal_links={n_links} "
        f"forest_titles={n_titles} name_map={len(link_map)}"
    )


if __name__ == "__main__":
    main()
