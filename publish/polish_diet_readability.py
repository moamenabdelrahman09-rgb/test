# -*- coding: utf-8 -*-
"""Polish Diet.html: remove feminine imperatives, improve readability typography."""
from __future__ import annotations

import re
from pathlib import Path

HTML = Path(__file__).resolve().parents[1] / "book" / "export" / "Diet.html"

# Longest first — feminine imperative / feminine-address forms only
FEMININE_MAP = [
    ("حطّيها في الفرن", "حطّها في الفرن"),
    ("ادخليها فرن", "حطّها في الفرن"),
    ("ادخليها", "حطّها"),
    ("حطّيها", "حطّها"),
    ("حطّيه", "حطّه"),
    ("اتركيها", "سيبها"),
    ("اتركيه", "سيبه"),
    ("اغسليها", "اغسلها"),
    ("اخلطيها", "خلّطها"),
    ("قطّعيها", "قطّعها"),
    ("سيبيها", "سيبها"),
    ("غطّيها", "غطّها"),
    ("افرديها", "افردها"),
    ("شيليها", "شيلها"),
    ("حمّريها", "حمّرها"),
    ("قدّميها", "قدّمها"),
    ("اعمليها", "اعملها"),
    ("استخدميها", "استعملها"),
    ("استعمليها", "استعملها"),
    ("اخبزيها", "حطّها في الفرن"),
    ("اسلقيها", "اغليها"),
    ("انزليها", "انزلها"),
    ("نزّليها", "نزّلها"),
    ("وزّعيها", "وزّعها"),
    ("رشّيها", "رشّها"),
    ("اسقيها", "اسقِها"),
    ("افتحيها", "افتحها"),
    ("اقفليها", "اقفلها"),
    ("اطفيها", "اطفِها"),
    ("يمكنكِ", "تقدر"),
    ("عليكِ", "عليك"),
    ("أنتِ", "إنت"),
    ("انتِ", "إنت"),
    ("تأكدي", "اتأكد"),
    ("احرصي", "خلّ بالك"),
    ("أضيفي", "ضيف"),
    ("اضيفي", "ضيف"),
    ("استخدمي", "استعمل"),
    ("اتركي", "سيب"),
    ("اغسلي", "اغسل"),
    ("اخلطي", "خلّط"),
    ("ضعي", "حطّ"),
    ("اخبزي", "حطّه في الفرن"),
    ("اسلقي", "اغلي"),
    ("حركي", "حرّك"),
    ("اسكبي", "صبّ"),
    ("زيّني", "زيّن"),
    ("زيني", "زيّن"),
    ("اقلبي", "اقلب"),
    ("قلّبي", "قلّب"),
    ("ادخلي", "ادخل"),
    ("انزلي", "انزل"),
    ("شيلي", "شيل"),
    ("حمّري", "حمّر"),
    ("قدّمي", "قدّم"),
    ("خلّطي", "خلّط"),
    ("ضيفي", "ضيف"),
    ("اعملي", "اعمل"),
    ("استعملي", "استعمل"),
    ("افردي", "افرد"),
    ("شوّحي", "شوّح"),
    ("شوحي", "شوّح"),
    ("نشّفي", "نشّف"),
    ("نشفي", "نشّف"),
    ("اهرسي", "اهرس"),
    ("اهرِسي", "اهرس"),
    ("سخّني", "سخّن"),
    ("سخني", "سخّن"),
    ("نزّلي", "نزّل"),
    ("نزلي", "نزّل"),
    ("وزّعي", "وزّع"),
    ("وزعي", "وزّع"),
    ("رشّي", "رشّ"),
    ("اسقي", "اسقِ"),
    ("اقفلي", "اقفل"),
    ("افتحي", "افتح"),
    ("اضربي", "اضرب"),
    ("اضغطي", "اضغط"),
    ("اعصري", "اعصر"),
    ("اقطعي", "اقطع"),
    ("قطّعي", "قطّع"),
    ("قطعي", "قطّع"),
    ("وغطّي", "وغطّ"),
    ("غطّي", "غطّ"),
    ("غطي", "غطّ"),
    ("سيبي", "سيب"),
    ("حطّي", "حطّ"),
    ("حطي", "حطّ"),
    ("تقدري", "تقدر"),
    ("تعملي", "تعمل"),
    ("تستخدمي", "تستخدم"),
    ("تضيفي", "تضيف"),
    ("تقطعي", "تقطّع"),
    ("تخلّطي", "تخلّط"),
    ("تسخّني", "تسخّن"),
    ("تغطّي", "تغطّ"),
    ("تحطّي", "تحطّ"),
    ("تسيبي", "تسيب"),
    ("تقدّمي", "تقدّم"),
    # feminine adjectives in instructions (not product names)
    ("نار هادية", "نار واطي"),
    ("على نار هادية", "على نار واطي"),
    ("نار واطية", "نار واطي"),
    ("على نار واطية", "على نار واطي"),
    ("نار عالية", "نار عالي"),
    ("على نار عالية", "على نار عالي"),
    ("وهي سخنة", "وهي سخن"),
    ("قدّمها سخنة", "قدّمها سخن"),
    ("سخنة.", "سخن."),
    ("دافية", "دافي"),
    ("دافية.", "دافي."),
    ("كريمية", "كريمي"),
    ("ناعمة", "ناعم"),
    ("واضحة", "واضح"),
    ("مطاطية", "مطاطي"),
    ("مائية", "مائي"),
    ("مقرمشة", "مقرمش"),
    ("مقرمشين", "مقرمش"),
]

# صفي is imperative (masculine-looking) but listed as feminine variant of صفّي — normalize
FEMININE_MAP.extend([
    ("صفّي", "صفّ"),
    ("صفي", "صفّ"),
    ("<strong>سهلة</strong>", "<strong>سهل</strong>"),
    ("<strong>متوسطة</strong>", "<strong>متوسط</strong>"),
    ("<strong>صعبة</strong>", "<strong>صعب</strong>"),
    ("فقاقيع هادية", "فقاقيع هادي"),
    ("حرارة عالية", "حرارة عالي"),
    ("سرعة عالية", "سرعة عالي"),
    ("نار وسط عالية", "نار وسط عالي"),
    ("متوسطة السمك", "متوسط السمك"),
    ("محشية", "محشي"),
    ("مشوية", "مشوي"),
    ("مسلوقة", "مسلوق"),
    ("مفرومة", "مفروم"),
    ("مطبوخة", "مطبوخ"),
    ("مصفاة", "مصفى"),
    ("مبشورة", "مبشور"),
])

READABILITY_STYLE = """
<style id="v6-readability">
/* ——— Eye-comfort typography for long reading ——— */
body.book.digital-handbook,
body.book.composed-manuscript {
  font-family: "IBM Plex Sans Arabic", Tahoma, "Segoe UI", sans-serif !important;
  font-size: 10.75pt;
  line-height: 1.74;
  color: #2a302c !important;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
  font-feature-settings: "kern" 1, "liga" 1;
}

.digital-handbook .section-title,
.composed-manuscript .section-title {
  font-weight: 700 !important;
  line-height: 1.28 !important;
  letter-spacing: -0.012em;
  color: #142a20 !important;
}

.digital-handbook .subsection-title,
.composed-manuscript .subsection-title {
  font-weight: 600 !important;
  font-size: 1.02rem !important;
  line-height: 1.35 !important;
  color: #1a4d32 !important;
  margin-top: 1rem !important;
  margin-bottom: 0.45rem !important;
}

.digital-handbook .chapter-page .chapter-main p,
.composed-manuscript .chapter-page .chapter-main p,
.digital-handbook .chapter-page .chapter-main li,
.composed-manuscript .chapter-page .chapter-main li {
  line-height: 1.78 !important;
  margin-bottom: 0.42rem !important;
}

.digital-handbook .subtitle,
.composed-manuscript .subtitle {
  line-height: 1.55 !important;
  color: #4a5a52 !important;
}

/* Meal days */
.meal-day-compact .day-title {
  font-weight: 700 !important;
  line-height: 1.25 !important;
  color: #142a20 !important;
}
.meal-day-compact .day-kicker {
  color: #7a8680 !important;
  letter-spacing: 0.01em;
}
.meal-day-compact .slot-meal {
  font-weight: 600 !important;
  line-height: 1.42 !important;
  color: #1f2e26 !important;
}
.meal-day-compact .slot-macros,
.meal-day-compact .day-macro-chips {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
}
.meal-day-compact .slot-ings li {
  line-height: 1.58 !important;
  font-size: 0.84rem !important;
  color: #333 !important;
}
.meal-day-compact .slot-ings h4 {
  font-size: 0.78rem !important;
  font-weight: 600 !important;
  color: #5a6a62 !important;
  margin-bottom: 0.25rem !important;
}
.meal-day-compact .day-foot-tip {
  background: #f4f8f6 !important;
  border: 1px solid #dce8e1 !important;
  border-radius: 8px !important;
  padding: 0.45rem 0.6rem !important;
  color: #4a5a52 !important;
  line-height: 1.55 !important;
}

/* Recipes */
.touch-recipe .recipe-title,
.recipe-card .recipe-title {
  font-size: 1.12rem !important;
  font-weight: 700 !important;
  line-height: 1.32 !important;
  color: #142a20 !important;
}
.recipe-card h4 {
  font-size: 0.9rem !important;
  font-weight: 600 !important;
  color: #1a4d32 !important;
  margin: 0.75rem 0 0.35rem !important;
}
.recipe-card .macro-strip {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
  font-size: 0.84rem !important;
}
.recipe-card .equipment,
.recipe-card .recipe-facts {
  font-size: 0.82rem !important;
  line-height: 1.5 !important;
  color: #4a5a52 !important;
}
.recipe-card ol.steps-detailed li,
.touch-recipe .steps-detailed li {
  line-height: 1.84 !important;
  margin-bottom: 0.58rem !important;
  color: #2a302c !important;
}
.recipe-card .card-band {
  font-size: 0.84rem !important;
  line-height: 1.62 !important;
  color: #3a4540 !important;
}
.recipe-card .card-band h4 {
  font-size: 0.82rem !important;
  margin-bottom: 0.15rem !important;
}
.recipe-card .body {
  background: #fcfdfc !important;
}

/* TOC & index */
.toc-list a {
  line-height: 1.55 !important;
  color: #1a4d32 !important;
}
.weeks-index .week-day-link {
  font-weight: 600 !important;
}

/* Calories guide */
.calories-guide .cal-name {
  font-weight: 600 !important;
}
.calories-guide .cal-macros {
  font-variant-numeric: tabular-nums;
  font-size: 0.8rem !important;
}

/* Links — softer green, not harsh */
.digital-handbook a,
.composed-manuscript a {
  color: #156b42 !important;
  text-decoration-color: rgba(21, 107, 66, 0.35) !important;
}

@media print {
  body.book.digital-handbook,
  body.book.composed-manuscript {
    font-size: 10pt !important;
    line-height: 1.68 !important;
    color: #222 !important;
  }
  .recipe-card ol.steps-detailed li,
  .touch-recipe .steps-detailed li {
    line-height: 1.76 !important;
    margin-bottom: 0.48rem !important;
  }
  .meal-day-compact .slot-ings li {
    font-size: 0.8rem !important;
  }
  a { color: #1a1a1a !important; text-decoration: none !important; }
}
</style>
"""


def strip_feminine(text: str) -> str:
    for old, new in FEMININE_MAP:
        text = text.replace(old, new)
    return text


def main() -> None:
    html = HTML.read_text(encoding="utf-8")
    before = sum(html.count(old) for old, _ in FEMININE_MAP)

    html = strip_feminine(html)

    after = sum(html.count(old) for old, _ in FEMININE_MAP)
    print(f"feminine replacements: ~{before - after} (remaining hits: {after})")

    if 'id="v6-readability"' not in html:
        html = html.replace("</head>", READABILITY_STYLE + "\n</head>", 1)
    else:
        # refresh readability block
        html = re.sub(
            r'<style id="v6-readability">[\s\S]*?</style>\s*',
            READABILITY_STYLE + "\n",
            html,
            count=1,
        )

    HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {HTML} ({HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
