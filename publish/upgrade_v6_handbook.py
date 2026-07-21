# -*- coding: utf-8 -*-
"""Prepare diet-handbook-egyptian-expanded-v6 for professional PDF."""
from __future__ import annotations

import re
from pathlib import Path

SRC = Path(r"c:\Users\mom46\Downloads\diet-handbook-egyptian-expanded-v6 (1).html")
OUT = Path(__file__).resolve().parents[1] / "book" / "export" / "Diet.html"

PRINT_STYLE = """
<style id="v6-print-polish">
/* Ingredients grid */
.digital-handbook .ingredient-lines,
.composed-manuscript .ingredient-lines {
  display: grid !important;
  grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  gap: 0.35rem 0.65rem !important;
  list-style: none !important;
  margin: 0.15rem 0 0.55rem !important;
  padding: 0 !important;
}
@media (min-width: 720px) {
  .digital-handbook .ingredient-lines,
  .composed-manuscript .ingredient-lines {
    grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
  }
}
.digital-handbook .ingredient-lines li,
.composed-manuscript .ingredient-lines li {
  display: inline-flex !important;
  flex-wrap: wrap !important;
  align-items: baseline !important;
  gap: 0.2rem 0.3rem !important;
  background: #f3f7f5 !important;
  border: 1px solid #dce8e1 !important;
  border-radius: 8px !important;
  padding: 0.3rem 0.5rem !important;
  margin: 0 !important;
  font-size: 0.84rem !important;
  line-height: 1.4 !important;
}
.digital-handbook .ingredient-lines .ing-name,
.composed-manuscript .ingredient-lines .ing-name {
  color: #17623d !important;
  font-weight: 600 !important;
}
.digital-handbook .ingredient-lines .ing-qty,
.composed-manuscript .ingredient-lines .ing-qty {
  color: #1a1a1a !important;
  font-weight: 700 !important;
  white-space: nowrap !important;
  direction: ltr !important;
}

/* Recipe steps spacing */
.touch-recipe .steps-detailed li,
.digital-handbook .recipe-card ol.steps-detailed li,
.composed-manuscript .recipe-card ol.steps-detailed li {
  margin-bottom: 0.65rem !important;
  line-height: 1.78 !important;
}

/* Combined 56-day plan + weeks index */
.weeks-plan-combined > .weeks-plan-header {
  padding: 0.45rem 0 0.35rem !important;
  margin-bottom: 0.35rem !important;
  border: none !important;
  background: none !important;
  box-shadow: none !important;
}
.weeks-plan-combined .weeks-plan-header .part-label {
  display: block;
  margin-bottom: 0.15rem;
  font-size: 0.72rem;
  color: #6a7a72;
}
.weeks-plan-combined .weeks-plan-header .section-title {
  font-size: 1.35rem !important;
  margin: 0 0 0.2rem !important;
}
.weeks-plan-combined .weeks-plan-header .subtitle {
  font-size: 0.82rem !important;
  margin: 0 !important;
  line-height: 1.45;
}
.weeks-plan-combined .weeks-index-grid { gap: 0.35rem !important; }
.weeks-plan-combined .week-index-row { padding: 0.35rem 0.5rem !important; }

/* Combined recipes library + index */
.recipes-plan-combined > .recipes-plan-header {
  padding: 0.45rem 0 0.35rem !important;
  margin-bottom: 0.35rem !important;
  border: none !important;
  background: none !important;
  box-shadow: none !important;
}
.recipes-plan-combined .recipes-plan-header .part-label {
  display: block;
  margin-bottom: 0.15rem;
  font-size: 0.72rem;
  color: #6a7a72;
}
.recipes-plan-combined .recipes-plan-header .section-title {
  font-size: 1.3rem !important;
  margin: 0 0 0.2rem !important;
}
.recipes-plan-combined .recipes-plan-header .subtitle {
  font-size: 0.8rem !important;
  margin: 0 !important;
}
.recipes-plan-combined .chapter-main { padding-top: 0.2rem !important; }
.recipes-plan-combined .toc-list { margin: 0.3rem 0 !important; }

/* Meal day compact spacing */
.meal-day-compact .meal-slot { margin-bottom: 0.45rem !important; }
.meal-day-compact .day-foot-tip { margin-top: 0.5rem !important; font-size: 0.78rem !important; }

/* Touch category headers */
.touch-category-header {
  margin: 1.2rem 0 0.65rem !important;
  padding: 0.65rem 0.85rem !important;
}

@media print {
  .digital-handbook .ingredient-lines,
  .composed-manuscript .ingredient-lines {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  }
  .weeks-plan-combined {
    break-after: page !important;
    page-break-after: always !important;
    break-inside: avoid !important;
    page-break-inside: avoid !important;
    padding: 0.35rem 0.45rem !important;
    margin: 0 !important;
  }
  .weeks-plan-combined .weeks-index-grid {
    display: grid !important;
    grid-template-columns: 1fr 1fr !important;
    gap: 0.28rem 0.45rem !important;
  }
  .weeks-plan-combined .week-index-row {
    grid-template-columns: 5.2rem 1fr !important;
    padding: 0.25rem 0.4rem !important;
  }
  .weeks-plan-combined .week-index-title { font-size: 0.82rem !important; }
  .weeks-plan-combined .week-day-link {
    padding: 0.18rem 0.38rem !important;
    font-size: 0.68rem !important;
  }
  .recipes-plan-combined {
    break-after: page !important;
    page-break-after: always !important;
    break-inside: avoid !important;
    page-break-inside: avoid !important;
    padding: 0.35rem 0.45rem !important;
    margin: 0 !important;
  }
  .touch-category-section { break-before: page !important; }
  .touch-category-section:first-of-type { break-before: auto !important; }
  .touch-recipe {
    break-before: page !important;
    break-inside: auto !important;
    page-break-inside: auto !important;
  }
  .touch-category-header { break-after: avoid !important; }
}
</style>
"""

# Egyptian dialect: recipe text only (steps + card bands inside recipe-card)
DIALECT_MAP = [
    (r"حسب الاحتياج", "على مزاجك"),
    (r"حسب الرغبة", "على مزاجك"),
    (r"على نار متوسطة", "على نار وسط"),
    (r"نار متوسطة", "نار وسط"),
    (r"على نار هادية", "على نار واطية"),
    (r"نار هادية", "نار واطية"),
    (r"نار عالية", "نار عالية"),  # already fine in Egyptian
    (r"سخّن", "سخّن"),
    (r"اخلط", "خلّط"),
    (r"اخبز", "حطّه في الفرن"),
    (r"اشوي", "شوّح"),
    (r"اسلق", "اغلي"),
    (r"صب ", "صبّ "),
    (r"يرش", "رشّ"),
    (r"يفضل أن", "الأحسن"),
    (r"يمكنك", "تقدر"),
    (r"يمكن ", "ممكن "),
    (r"ينصح", "ننصح"),
    (r"يُنصح", "ننصح"),
    (r"للحصول على", "عشان توصل لـ"),
    (r"بعد ذلك", "بعدها"),
    (r"في البداية", "في الأول"),
    (r"أيضًا", "كمان"),
    (r"أيضا", "كمان"),
    (r"علاوة على ذلك", "كمان"),
    (r"بالإضافة إلى", "زوّد"),
    (r"من ثم", "وبعدها"),
    (r"إلى ", "لـ "),
    (r"الى ", "لـ "),
    (r"التقديم أو التسخين", "التسخين والتقديم"),
    (r"علامة النجاح", "تعرف إنها تمام لما"),
    (r"الاستواء الصح", "الاستواء المظبوط"),
    (r"تتوزن", "تتوزّن"),
    (r"يتم ", "بيتحصل "),
    (r"يتمّ", "بيتحصل"),
    (r"يُضاف", "تزوّد"),
    (r"يضاف", "تزوّد"),
    (r"يُترك", "سيبه"),
    (r"يترك", "سيبه"),
    (r"يُغطى", "غطّيه"),
    (r"يغطى", "غطّيه"),
    (r"يُقدَّم", "قدّمه"),
    (r"يُقدم", "قدّمه"),
    (r"يُحفظ", "يتحفظ"),
    (r"يحفظ", "يتحفظ"),
    (r"يُسخَّن", "يسخّن"),
    (r"يُسخن", "يسخّن"),
    (r"على الطريقة السعودية", "مصري"),
    (r"استخدم", "استعمل"),
    (r"حسب رغبتك", "على مزاجك"),
    (r"طريقة تحضير", "طريقة السوا"),
    (r"الطريقة بالمصري", "طريقة السوا بالمصري"),
    (r"قبل الاستخدام", "قبل ما تستخدمها"),
    (r"قبل التقديم", "قبل ما تقدّمها"),
    (r"ادخله فرن", "حطّه في الفرن"),
    (r"ادخلها فرن", "حطّيها في الفرن"),
    (r"اخبزه", "حطّه في الفرن"),
    (r"اخبزها", "حطّيها في الفرن"),
]

MEAL_NAME_MAP = [
    ("بيض بالطماطم على الطريقة السعودية مع فراخ", "شكشوكة بيض بالطماطم مع فراخ"),
    ("كفتة مشوية على الطريقة السعودية مع سلطة", "كفتة مشوية مع سلطة"),
    ("كوسة محشي على الطريقة السعودية لايت", "كوسة محشية لايت"),
    ("متبل باذنجان على الطريقة السعودية مع فراخ مشوية", "متبل باذنجان مع فراخ مشوية"),
]

TOC_OLD = (
    '<li><a href="#section-meal-plan">2 · خطة الـ56 يوم</a></li>'
    '<li><a href="#weeks-index">↳ فهرس الأسابيع</a></li>'
)
TOC_NEW = '<li><a href="#section-meal-plan">2 · خطة الـ56 يوم · فهرس الأسابيع</a></li>'

RECIPES_DIVIDER = re.compile(
    r'<section class="part-divider-page section-divider touch-divider"[^>]*id="section-recipes"[^>]*>.*?</section>\s*'
    r'<article class="chapter chapter-page touch-index"[^>]*id="touch-recipes-index"[^>]*>\s*'
    r'<header class="chapter-cover section-divider">\s*'
    r'<h1 class="section-title">فهرس الوصفات</h1>\s*'
    r'<p class="subtitle">[^<]*</p>\s*</header>',
    re.S,
)

RECIPES_COMBINED_HEADER = """<article class="chapter chapter-page touch-index recipes-plan-combined" data-component="chapter-page" dir="rtl" id="section-recipes">
<span id="touch-recipes-index" hidden=""></span>
<header class="chapter-cover section-divider recipes-plan-header">
<span class="part-label">القسم 3</span>
<h1 class="section-title">مكتبة الوصفات اللايت</h1>
<p class="subtitle">فطار · غدا وعشا · عصاير · حلويات · آيس كريم · تتبيلات وصوصات — كل الوصفات بالجرام وطريقة السوا بالمصري.</p>
</header>"""

MEAL_PLAN_OLD = re.compile(
    r'<section class="part-divider-page section-divider"[^>]*id="section-meal-plan"[^>]*>.*?</section>\s*'
    r'<article class="chapter chapter-page weeks-index"[^>]*id="weeks-index"[^>]*>\s*'
    r'<header class="chapter-cover section-divider">\s*'
    r'<h1 class="section-title">فهرس الأسابيع</h1>\s*'
    r'<p class="subtitle">[^<]*</p>\s*</header>',
    re.S,
)

MEAL_PLAN_COMBINED = """<article class="chapter chapter-page weeks-index weeks-plan-combined" data-component="chapter-page" dir="rtl" id="section-meal-plan">
<span id="weeks-index" hidden=""></span>
<header class="chapter-cover section-divider weeks-plan-header">
<span class="part-label">القسم 2</span>
<h1 class="section-title">خطة 56 يومًا</h1>
<p class="subtitle">كل يوم: فطار · سناك · غدا · سناك · عشاء — مع السعرات وروابط الوصفات. · ٨ أسابيع · ٥٦ يومًا — اضغط اليوم للانتقال مباشرة.</p>
</header>"""


def apply_dialect(text: str) -> str:
    for old, new in DIALECT_MAP:
        text = text.replace(old, new)
    return text


def transform_recipe_card(match: re.Match[str]) -> str:
    card = match.group(0)
    card = apply_dialect(card)
    if 'data-component="recipe-card"' not in card:
        card = re.sub(
            r'(<article class="recipe-card[^"]*")',
            r'\1 data-component="recipe-card"',
            card,
            count=1,
        )
    return card


def main() -> None:
    html = SRC.read_text(encoding="utf-8")

    # Fix duplicate DOCTYPE
    html = re.sub(r"<!--[^>]*-->\s*<!DOCTYPE html>\s*", "", html, count=1)
    html = html.replace("<!DOCTYPE html>\n\n", "<!DOCTYPE html>\n", 1)

    # TOC
    html = html.replace(TOC_OLD, TOC_NEW)

    # Merge meal plan + weeks index
    html = MEAL_PLAN_OLD.sub(MEAL_PLAN_COMBINED, html)

    # Merge recipes divider + index
    html = RECIPES_DIVIDER.sub(RECIPES_COMBINED_HEADER, html)

    # Meal slot names (Saudi → Egyptian)
    for old, new in MEAL_NAME_MAP:
        html = html.replace(old, new)

    html = html.replace(
        "طريقة تحضير مصرية واضحة",
        "طريقة السوا بالمصري خطوة بخطوة",
    )

    # Dialect in recipe cards only
    html = re.sub(
        r'<article class="recipe-card[\s\S]*?</article>',
        transform_recipe_card,
        html,
    )

    # Move expanded-recipes inside main (before calories guide)
    m = re.search(
        r'(<section class="touch-category-section"[^>]*id="expanded-recipes"[\s\S]*?</section>)\s*</body>',
        html,
    )
    if m:
        block = m.group(1)
        html = html.replace(block, "", 1)
        marker = '<article class="chapter chapter-page calories-guide"'
        if marker in html:
            html = html.replace(marker, f"{block}\n{marker}", 1)
        else:
            html = html.replace("</main>", f"\n{block}\n</main>", 1)

    # Inject print polish CSS before </head>
    if 'id="v6-print-polish"' not in html:
        html = html.replace("</head>", PRINT_STYLE + "\n</head>", 1)

    OUT.write_text(html, encoding="utf-8")
    n_recipes = len(re.findall(r'id="recipe-(?:TOUCH|NEW)-', html))
    n_days = len(re.findall(r'data-component="meal-day"', html))
    print(f"Wrote {OUT}")
    print(f"recipes={n_recipes} meal-days={n_days} bytes={OUT.stat().st_size:,}")


if __name__ == "__main__":
    main()
