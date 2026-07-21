#!/usr/bin/env python3
"""Scrub leftover English instructional prose in part-04 recipes + cheat meal."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"d:/work/projects/Project-Atlas")
RECIPES = ROOT / "book" / "part-04-recipes"
CHEAT = ROOT / "book" / "part-05-8-week-program" / "cheat-meal-strategy.md"

# Instructional English verbs/words (body prose), case-insensitive
VERB_RE = re.compile(
    r"\b(Mix|Add|Bake|Cook|Serve|Whisk|Blend|Freeze|Stir|Heat|Preheat|Transfer|"
    r"Season|Grill|Air-fry|Air fry|until|minutes|optional|Toss|Combine|Refrigerate|"
    r"Store|Keep|Shake|Microwave|Yes —|No —)\b",
    re.I,
)

SECTION_HEADER_MAP = {
    "## Instructions": "## طريقة التحضير",
    "## التعليمات": "## طريقة التحضير",
    "## Storage": "## التخزين",
    "## Reheating": "## إعادة التسخين",
    "## Meal Prep": "## تجهيز مسبق",
    "## Chef Tips": "## نصائح الشيف",
    "## Substitutions": "## البدائل",
    "## Equipment": "## المعدات",
    "## Metadata": "## البيانات الوصفية",
    "## Official Tags": "## الوسوم الرسمية",
    "## Nutrition": "## التغذية",
}

# Simple whole-line English → Arabic for common leftover section labels / crumbs
LINE_SUBS = [
    (re.compile(r"^### Worksheet\s*$", re.M), "### ورقة العمل"),
    (re.compile(r"^### Nutrition \(dictionary-calculated\)\s*$", re.M), "### التغذية (محسوبة من القاموس)"),
    (re.compile(r"\| Servings \| Serving weight \(g\) \| kcal \| Protein \| Carbs \| Fat \| Fiber \|"),
     "| الحصص | وزن الحصة (غ) |kcal| بروتين | كارب | دهون | ألياف |"),
    (re.compile(r"\| kcal \| P \| C \| F \| Fiber \| Serving g \|"),
     "|kcal| بروتين | كارب | دهون | ألياف | وزن الحصة غ |"),
    (re.compile(r"\| \*\*Total\*\*"), "| **المجموع**"),
    (re.compile(r"\| \*\*Batch\*\*"), "| **الدفعة**"),
    (re.compile(r"\(cooked approx\. plated\)"), "(مطبوخ تقريبي · مقدَّم)"),
    (re.compile(r"\*\*الفئة:\*\* Desserts"), "**التصنيف:** حلويات"),
    (re.compile(r"\*\*الفئة:\*\* Protein Drinks"), "**التصنيف:** مشروبات بروتين"),
    (re.compile(r"\*\*الفئة:\*\* Ice Cream"), "**التصنيف:** آيس كريم"),
    (re.compile(r"\*\*الفئة:\*\* Sauces"), "**التصنيف:** صلصات"),
    (re.compile(r"\*\*Category:\*\*"), "**التصنيف:**"),
    (re.compile(r"\*\*Recipe ID:\*\*"), "**معرّف الوصفة:**"),
    (re.compile(r"\*\*English name:\*\*"), "**الاسم الإنجليزي:**"),
    (re.compile(r"\*\*Servings:\*\*"), "**الحصص:**"),
]


def is_exempt_line(line: str, section: str | None) -> bool:
    s = line.strip()
    if not s:
        return True
    if s.startswith(">"):
        return True
    if "الاسم الإنجليزي" in s or "English name" in s:
        return True
    if "معرّف الوصفة" in s or "Recipe ID" in s:
        return True
    # Official tags line(s)
    if s.startswith("`") and "·" in s:
        return True
    if re.match(r"^`[^`]+`(\s*·\s*`[^`]+`)*\s*$", s):
        return True
    # Dictionary ingredient / nutrition tables — keep EN ingredient names
    if "|" in s:
        return True
    # Table header separator
    if re.match(r"^\|?[\s\-:|]+\|?$", s):
        return True
    return False


def scrub_recipe(text: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    for en, ar in SECTION_HEADER_MAP.items():
        if en in text and en != ar:
            text = text.replace(en, ar)
            notes.append(f"header:{en}->{ar}")

    for cre, repl in LINE_SUBS:
        new, n = cre.subn(repl, text)
        if n:
            text = new
            notes.append(f"line_subx{n}")

    # Flag remaining instructional EN outside exempt lines (report only; auto-fix hard)
    section = None
    remaining = []
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^##\s+(.+)$", line)
        if m:
            section = m.group(1).strip()
            continue
        if is_exempt_line(line, section):
            continue
        if VERB_RE.search(line):
            remaining.append(f"L{i}[{section}]: {line.strip()[:100]}")
    return text, notes, remaining  # type: ignore


def main() -> None:
    touched = []
    all_remaining = []
    for path in sorted(RECIPES.rglob("r-*.md")):
        raw = path.read_text(encoding="utf-8")
        new, notes, remaining = scrub_recipe(raw)  # type: ignore
        if remaining:
            all_remaining.append((str(path.relative_to(RECIPES)), remaining))
        if new != raw:
            path.write_text(new, encoding="utf-8", newline="\n")
            touched.append(str(path.relative_to(RECIPES)))

    # Cheat meal full Arabic rewrite
    cheat_ar = """# استراتيجية الوجبة المرنة (Cheat Meal)

المصدر: `MEAL_ENGINE.md`

## القواعد
- وجبة مرنة **واحدة** كحد أقصى في الأسبوع (غداء أو عشاء).
- بقية اليوم تبقى على الخطة قدر الإمكان عمليًا.
- اليوم التالي: العودة إلى الأهداف العادية — **بدون** تجويع، وبدون إلزام كارديو «عقابي».

## إرشاد الحصص
- فضّل وجبة جالسة على الطاولة؛ وتوقّف عند الشبع المريح.
- حافظ على مثبت بروتين إن أمكن (لحم، سمك، بيض، ألبان).
- فضّل الماء / المشروبات الدايت على الغازيات السكرية عندما يسهل ذلك.

## الاستشفاء (نفس اليوم / صباح اليوم التالي)
1. أنهِ اليوم بماء الخطة (3+ لتر).
2. إفطار اليوم التالي: يوم عادي عالي البروتين حسب الخطة.
3. لا تتخطَّ وجبات لتعويض السعرات.
4. سجّل درجة الالتزام بصدق في مراجعة التقدم الأسبوعية.

## خيار المطعم
يمكن أن **تستبدل** وجبة مطعم غداءً أو عشاءً واحدًا. عدّل الوجبات الخفيفة/المتبقية بحيث تعود الإجماليات اليومية إلى 1950–2050 سعرة و175–185 غ بروتين متى أمكن.
"""
    cheat_raw = CHEAT.read_text(encoding="utf-8") if CHEAT.exists() else ""
    if cheat_raw.strip() != cheat_ar.strip():
        CHEAT.write_text(cheat_ar, encoding="utf-8", newline="\n")
        touched.append(str(CHEAT.relative_to(ROOT)))

    report = ROOT / "_scrub_en_prose_report.txt"
    lines = [
        f"files_touched={len(touched)}",
        f"recipes_dir={RECIPES}",
        "",
        "=== TOUCHED ===",
        *touched,
        "",
        "=== REMAINING VERB HITS (manual) ===",
    ]
    for rel, hits in all_remaining:
        lines.append(f"--- {rel}")
        lines.extend(f"  {h}" for h in hits[:20])
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"files_touched={len(touched)}")
    print(f"remaining_files_with_verbs={len(all_remaining)}")
    print(f"report={report}")


if __name__ == "__main__":
    main()
