# -*- coding: utf-8 -*-
"""Step 1 sample — presentation polish only. Manuscript content frozen."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import compose as C

ROOT = C.ROOT
BOOK = C.BOOK
OUT_HTML = BOOK / "export" / "sample-publication.html"

SLOT_ORDER = [
    "breakfast",
    "lunch",
    "dinner",
    "morning-snack",
    "afternoon-snack",
    "evening-snack",
]


def _extract_slots(meal_html: str) -> dict[str, str]:
    """Pull complete meal-slot blocks (nested-div safe)."""
    slots: dict[str, str] = {}
    for m in re.finditer(r'<div class="meal-slot" data-slot="([^"]+)">', meal_html):
        key = m.group(1)
        start = m.start()
        i = m.end()
        depth = 1
        while i < len(meal_html) and depth:
            next_open = meal_html.find("<div", i)
            next_close = meal_html.find("</div>", i)
            if next_close == -1:
                break
            if next_open != -1 and next_open < next_close:
                depth += 1
                i = next_open + 4
            else:
                depth -= 1
                i = next_close + len("</div>")
        slots[key] = meal_html[start:i]
    return slots


def polish_sample_html(html: str) -> str:
    """Reader-facing presentation tweaks — sample DOM only."""

    # Drop developer-facing recipe IDs from meal lines (keep macros)
    html = re.sub(
        r'<span class="recipe-id-subtle">[A-Z]{2,5}-\d{3}</span>\s*',
        "",
        html,
    )
    # Alternatives: keep recipe name link only
    html = re.sub(
        r'(class="meta alt">بديل:\s*<a[^>]*>[^<]*</a>)\s*<span class="recipe-id-subtle">[^<]*</span>',
        r"\1",
        html,
    )

    # Hide English/tag clutter blocks if any slipped through
    html = re.sub(
        r'<div class="pill-row">.*?</div>\s*',
        "",
        html,
        flags=re.S,
    )
    # Duplicate nutrition table under badges — strip for glanceability
    html = re.sub(
        r"<h4>القيم الغذائية \(لكل حصة\)</h4>\s*"
        r'<div class="nutrition-block">.*?</div>\s*',
        "",
        html,
        flags=re.S,
    )

    # Reorder meal-day slots: Breakfast → Lunch → Dinner → Snacks
    mday = re.search(
        r'(<section class="meal-day[^"]*"[^>]*>)(.*?)(</section>)',
        html,
        flags=re.S,
    )
    if mday:
        head, body, tail = mday.group(1), mday.group(2), mday.group(3)
        slots = _extract_slots(body)
        # strip old slots from body prologue (header + macros)
        prologue = re.sub(
            r'<div class="meal-slot".*?(?=<div class="meal-slot"|$)',
            "",
            body,
            flags=re.S,
        )
        # prologue may still have leftover — cut at first meal-slot
        prologue = re.split(r'<div class="meal-slot"', body, maxsplit=1)[0]

        rebuilt = [prologue, '<div class="meal-main-group">']
        for key in ("breakfast", "lunch", "dinner"):
            if key in slots:
                rebuilt.append(slots[key])
        rebuilt.append("</div>")
        snack_keys = [k for k in ("morning-snack", "afternoon-snack", "evening-snack") if k in slots]
        if snack_keys:
            rebuilt.append('<div class="meal-snack-group">')
            rebuilt.append('<p class="meal-group-label">السناكات</p>')
            for key in snack_keys:
                rebuilt.append(slots[key])
            rebuilt.append("</div>")
        html = html[: mday.start()] + head + "".join(rebuilt) + tail + html[mday.end() :]

    # Soften “1 حصص” grammar in sample meta if still present (presentation)
    html = html.replace("1 حصص", "حصة واحدة")
    html = html.replace("· 1 حصص", "· حصة واحدة")

    # Day goal tags → soft chips (same words, presentation only)
    def _chip_day_goal(m: re.Match) -> str:
        parts = [p.strip() for p in m.group(1).split("·") if p.strip()]
        chips = "".join(f'<span class="day-chip">{p}</span>' for p in parts)
        return f'<p class="day-goal">{chips}</p>'

    html = re.sub(
        r'<p class="day-goal">([^<]*)</p>',
        _chip_day_goal,
        html,
    )

    return html


def compose_sample() -> Path:
    C.READER_MODE = True
    parts: list[str] = []

    def add(path: Path):
        md = path.read_text(encoding="utf-8")
        parts.append(C.detect_and_render(path, md))

    add(BOOK / "00-front-matter" / "01-cover" / "chapter.md")

    parts.append(
        """
<nav class="toc chapter-page" id="fm-toc" dir="rtl" data-component="toc">
  <h1 class="section-title">المحتويات</h1>
  <p>انتقل سريعًا إلى ما تحتاجه اليوم.</p>
  <hr class="section-rule" />
  <ul class="toc-list">
    <li><a href="#fm-cover">الغلاف</a></li>
    <li><a href="#part-01-foundations-06-profile-goals-chapter">ملفك وأهدافك</a></li>
    <li><a href="#recipe-BRK-001">وعاء زبادي يوناني بالتوت واللوز</a></li>
    <li><a href="#recipe-BRK-002">أومليت بياض وسبانخ مع بيضة كاملة</a></li>
    <li><a href="#p5-w01-d01">اليوم 01 · الأسبوع 01</a></li>
  </ul>
</nav>
"""
    )

    add(BOOK / "part-01-foundations" / "06-profile-goals" / "chapter.md")

    r1 = C.render_recipe(
        (BOOK / "part-04-recipes" / "breakfast" / "r-001-greek-yogurt-berry-almond.md").read_text(
            encoding="utf-8"
        ),
        BOOK / "part-04-recipes" / "breakfast" / "r-001-greek-yogurt-berry-almond.md",
    )
    r2 = C.render_recipe(
        (BOOK / "part-04-recipes" / "breakfast" / "r-002-eggwhite-spinach-omelette.md").read_text(
            encoding="utf-8"
        ),
        BOOK / "part-04-recipes" / "breakfast" / "r-002-eggwhite-spinach-omelette.md",
    )
    parts.append(
        '<div class="recipe-library-grid page-cards">\n' + r1 + "\n" + r2 + "\n</div>"
    )

    add(BOOK / "part-05-8-week-program" / "week-01" / "days" / "day-01.md")

    body = polish_sample_html("\n".join(parts))

    doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>دليل خسارة الدهون الذكي — عينة</title>
  <link rel="stylesheet" href="../../styles/book.css" />
  <link rel="stylesheet" href="sample-polish.css" />
  <script src="../../publish/vendor/paged.polyfill.js"></script>
</head>
<body class="book composed-manuscript sample-publication digital-handbook" data-sample="step1-reader" data-density="compact">
  <div class="sample-screen-note">عينة للتصفّح اليومي — التصميم فقط؛ المحتوى كما هو.</div>
  <main id="manuscript">
{body}
  </main>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT_HTML}")
    return OUT_HTML


if __name__ == "__main__":
    compose_sample()
