# -*- coding: utf-8 -*-
"""Translate English section headers + prose in ARF/GRL/EGY/SAU recipe cards to Arabic.
Preserves Recipe IDs, nutrition numbers, dictionary IDs, grams, Official Tags tokens, Hero format.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"d:\work\projects\Project-Atlas\book\part-04-recipes")
FOLDERS = ["air-fryer", "grill", "egyptian", "saudi"]

# Header replacements (exact line match after strip optional)
HEADER_MAP = {
    "## Metadata": "## البيانات الوصفية",
    "## Official Tags": "## الوسوم الرسمية",
    "## Equipment": "## المعدات",
    "## Ingredients (grams · dictionary IDs)": "## المكونات (غرام · معرّفات القاموس)",
    "## Instructions": "## التعليمات",
    "## Nutrition (dictionary-calculated)": "## التغذية (محسوبة من القاموس)",
    "### Worksheet": "### ورقة العمل",
    "### Per serving": "### لكل حصة",
    "## Storage": "## التخزين",
    "## Reheating": "## إعادة التسخين",
    "## Meal Prep": "## تجهيز الوجبات",
    "## Chef Tips": "## نصائح الشيف",
    "## Substitutions": "## البدائل",
    "## Storage / Reheating / Meal Prep": "## التخزين / إعادة التسخين / تجهيز الوجبات",
    "## Chef Tips / Substitutions": "## نصائح الشيف / البدائل",
}

META_FIELD = {
    "Field": "الحقل",
    "Value": "القيمة",
    "Difficulty": "الصعوبة",
    "Cost": "التكلفة",
    "Active time": "الوقت النشط",
    "Total time": "الوقت الإجمالي",
}

META_VALUE = {
    "Easy": "سهل",
    "Medium": "متوسط",
    "Hard": "صعب",
    "Budget": "اقتصادية",
    "Moderate Cost": "متوسطة",
    "Premium": "مرتفعة",
}

LABEL_MAP = [
    (r"\*\*Recipe ID:\*\*", "**معرّف الوصفة:**"),
    (r"\*\*English name:\*\*", "**الاسم الإنجليزي:**"),
    (r"\*\*English:\*\*", "**الاسم الإنجليزي:**"),
    (r"\*\*Category:\*\*", "**التصنيف:**"),
    (r"\*\*Servings:\*\*", "**الحصص:**"),
    (r"\*\*Source:\*\*", "**المصدر:**"),
]

# Common equipment / short phrases
EQ = {
    "Air fryer": "قلاية هوائية",
    "air fryer": "قلاية هوائية",
    "kitchen scale": "ميزان مطبخ",
    "scale": "ميزان",
    "tongs": "ملقط",
    "small bowl": "وعاء صغير",
    "bowl": "وعاء",
    "mixing bowl": "وعاء خلط",
    "Grill or grill pan": "شواية أو مقلاة شواء",
    "grill pan": "مقلاة شواء",
    "Grill pan": "مقلاة شواء",
    "Grill": "شواية",
    "grill": "شواية",
    "Pot": "قدر",
    "pot": "قدر",
    "pan for egg": "مقلاة للبيض",
    "Pan": "مقلاة",
    "pan": "مقلاة",
    "Baking sheet": "صينية خبز",
    "baking sheet": "صينية خبز",
    "sheet pan": "صينية",
    "oven": "فرن",
    "Oven": "فرن",
    "knife": "سكين",
    "cutting board": "لوح تقطيع",
    "spatula": "ملعقة تقليب",
    "skewer": "سيخ",
    "skewers": "أسياخ",
    "blender": "خلاط",
    "food processor": "مفرمة طعام",
    "microwave": "مايكروويف",
    "thermometer": "ميزان حرارة",
    "foil": "ورق فويل",
    "parchment": "ورق زبدة",
}


def translate_equipment_line(line: str) -> str:
    s = line
    # keep leading "- "
    for eng, ar in sorted(EQ.items(), key=lambda x: -len(x[0])):
        s = s.replace(eng, ar)
    return s


def translate_metadata_table(block: str) -> str:
    out = []
    for line in block.splitlines():
        if line.startswith("| Field"):
            out.append("| الحقل | القيمة |")
            continue
        if re.match(r"\|-+\|", line):
            out.append(line)
            continue
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|", line)
        if m:
            field, val = m.group(1).strip(), m.group(2).strip()
            field_ar = META_FIELD.get(field, field)
            # values like "8 min" / "22 min"
            val_ar = META_VALUE.get(val, val)
            val_ar = re.sub(r"\bmin\b", "د", val_ar)
            out.append(f"| {field_ar} | {val_ar} |")
            continue
        out.append(line)
    return "\n".join(out)


# Phrase-level helpers for common cooking English → Arabic (conservative)
PHRASES = [
    (r"\bRefrigerate\b", "برّد في الثلاجة"),
    (r"\bin airtight container\b", "في علبة محكمة"),
    (r"\bFreeze cooked chicken up to 2 months\b", "جمّد الدجاج المطبوخ حتى شهرين"),
    (r"\bFreeze\b", "جمّد"),
    (r"\bup to 2 months\b", "حتى شهرين"),
    (r"\bup to 1 month\b", "حتى شهر"),
    (r"\bdays fridge\b", "أيام في الثلاجة"),
    (r"\bfridge\b", "ثلاجة"),
    (r"\bfreezer\b", "فريزر"),
    (r"\bmo freezer\b", "شهرًا في الفريزر"),
    (r"\bAir fryer\b", "قلاية هوائية"),
    (r"\bair fryer\b", "قلاية هوائية"),
    (r"\bmicrowave covered\b", "مايكروويف مغطى"),
    (r"\bmicrowave\b", "مايكروويف"),
    (r"\bGrill pan\b", "مقلاة شواء"),
    (r"\bgrill pan\b", "مقلاة شواء"),
    (r"\boven\b", "فرن"),
    (r"\bBatch grill\b", "اشوِ دفعة"),
    (r"\bbreasts\b", "صدور"),
    (r"\bHigher protein:\b", "رفع بروتين:"),
    (r"\bLower calorie:\b", "خفض سعرات:"),
    (r"\bBudget:\b", "اقتصادي:"),
    (r"\bFlavor:\b", "نكهة:"),
    (r"\brecalc\b", "أعد الحساب"),
    (r"\brecalculate worksheet\b", "أعد حساب ورقة العمل"),
    (r"\bsame grams\b", "بنفس الجرامات"),
    (r"\bsame method\b", "بنفس الطريقة"),
    (r"\bPat chicken dry\b", "جفّف الدجاج بمنشفة"),
    (r"\bRest\b", "أرح"),
    (r"\bserve\b", "قدّم"),
    (r"\bServe\b", "قدّم"),
    (r"\bCoat chicken\b", "غطِّ الدجاج"),
    (r"\bcoat chicken\b", "غطِّ الدجاج"),
    (r"\binternal\b", "درجة حرارة داخلية"),
    (r"\bflip once\b", "اقلب مرة"),
    (r"\bAir-fry\b", "اقلي هوائيًا"),
    (r"\bair-fry\b", "اقلي هوائيًا"),
    (r"\bweigh\b", "وزّن"),
    (r"\bWeigh\b", "وزّن"),
    (r"\bMix\b", "اخلط"),
    (r"\bCook\b", "اطبخ"),
    (r"\bstore portions by weight\b", "خزّن الحصص بالوزن"),
    (r"\bwithout crowding\b", "دون ازدحام"),
    (r"\bin batches\b", "على دفعات"),
]


def apply_phrases(text: str) -> str:
    s = text
    for pat, rep in PHRASES:
        s = re.sub(pat, rep, s)
    return s


SECTION_ORDER_HINT = (
    "## التعليمات",
    "## التخزين",
    "## إعادة التسخين",
    "## تجهيز الوجبات",
    "## نصائح الشيف",
    "## البدائل",
    "## التخزين / إعادة التسخين / تجهيز الوجبات",
    "## نصائح الشيف / البدائل",
    "## المعدات",
)


def process_file(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8")
    original = raw

    # Hero must stay exactly
    # Labels
    for pat, rep in LABEL_MAP:
        raw = re.sub(pat, rep, raw)

    # Category English tokens on header line only — leave category names if English product names
    # Translate common category words on the meta line
    raw = raw.replace("**التصنيف:** Air Fryer", "**التصنيف:** قلاية هوائية")
    raw = raw.replace("**التصنيف:** Egyptian", "**التصنيف:** مصري")
    raw = raw.replace("**التصنيف:** Saudi", "**التصنيف:** سعودي")
    raw = raw.replace("**التصنيف:** Grill", "**التصنيف:** شواء")

    lines = raw.splitlines(keepends=True)
    out: list[str] = []
    i = 0
    in_meta_table = False
    current_section = None

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Section headers
        if stripped in HEADER_MAP:
            out.append(HEADER_MAP[stripped] + ("\n" if line.endswith("\n") else ""))
            current_section = HEADER_MAP[stripped]
            in_meta_table = stripped == "## Metadata"
            i += 1
            continue

        # Metadata table rows
        if current_section == "## البيانات الوصفية":
            if stripped.startswith("|"):
                # translate one line via helper
                translated = translate_metadata_table(stripped)
                out.append(translated + ("\n" if line.endswith("\n") else ""))
                i += 1
                continue
            if stripped == "" or stripped.startswith("##"):
                current_section = None if stripped.startswith("##") else current_section
                # fall through if new header — handled next loop; but we already didn't match
                if stripped.startswith("##"):
                    # re-process this line as header
                    continue
                out.append(line)
                i += 1
                continue

        # Official Tags: keep content, only header translated already
        if current_section == "## الوسوم الرسمية":
            out.append(line)
            if stripped.startswith("##"):
                pass
            elif stripped and not stripped.startswith("`"):
                out[-1] = line  # keep as-is
            i += 1
            if i < len(lines) and lines[i].strip().startswith("##"):
                current_section = None
            elif stripped == "" and i < len(lines):
                # peek
                pass
            # end section when blank followed by ## — simplify: clear on next ##
            if stripped.startswith("##"):
                current_section = None
                continue
            # detect end
            if i < len(lines) and lines[i].strip().startswith("##"):
                current_section = None
            continue

        # Equipment
        if current_section == "## المعدات":
            if stripped.startswith("##"):
                current_section = None
                continue
            if stripped:
                t = translate_equipment_line(stripped)
                t = apply_phrases(t)
                # still may have English left — keep middle dots
                out.append(t + ("\n" if line.endswith("\n") else ""))
            else:
                out.append(line)
            i += 1
            continue

        # Instructions / Storage / Reheating / Meal Prep / Chef Tips / Substitutions
        if current_section in SECTION_ORDER_HINT:
            if stripped.startswith("##"):
                current_section = None
                continue
            if stripped:
                # Don't touch lines that are only IDs arrows with numbers
                t = translate_instructionish(stripped)
                out.append(t + ("\n" if line.endswith("\n") else ""))
            else:
                out.append(line)
            i += 1
            continue

        # Nutrition / ingredients: leave numbers; optionally translate table column headers
        if stripped.startswith("| Field |"):
            out.append("| الحقل | القيمة |" + ("\n" if line.endswith("\n") else ""))
            i += 1
            continue
        if stripped.startswith("| ID | Ingredient |"):
            out.append("| المعرّف | المكوّن | الحالة | غ |" + ("\n" if line.endswith("\n") else ""))
            i += 1
            continue
        if stripped.startswith("| Servings | Serving weight"):
            out.append(
                "| الحصص | وزن الحصة (غ) | سعرات | بروتين | كارب | دهون | ألياف |"
                + ("\n" if line.endswith("\n") else "")
            )
            i += 1
            continue
        if stripped.startswith("| Servings | Serving wt"):
            out.append(
                "| الحصص | وزن الحصة غ | سعرات | بروتين | ك | د | ألياف |"
                + ("\n" if line.endswith("\n") else "")
            )
            i += 1
            continue
        if stripped.startswith("Per serving:"):
            out.append(stripped.replace("Per serving:", "لكل حصة:", 1) + ("\n" if line.endswith("\n") else ""))
            i += 1
            continue

        out.append(line)
        i += 1

        # Update current_section when we see headers we already handled via continue
        # (headers set current_section above)

    text = "".join(out)

    # Second pass: translate prose sections that mechanical pass left English
    text = second_pass_prose(text)

    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def translate_instructionish(s: str) -> str:
    """Best-effort line translation for instructions/tips/storage."""
    # Preserve dictionary IDs and numbers heavily
    t = apply_phrases(s)

    # Common step fragments
    reps = [
        ("medium-high", "حرارة متوسطة-عالية"),
        ("medium heat", "حرارة متوسطة"),
        ("high heat", "حرارة عالية"),
        ("low heat", "حرارة منخفضة"),
        ("per side", "لكل جانب"),
        ("/side", "/جانب"),
        ("min/side", "د/جانب"),
        ("Flip", "اقلب"),
        ("flip", "اقلب"),
        ("Sauté", "قلِّ"),
        ("sauté", "قلِّ"),
        ("brown chicken", "حمّر الدجاج"),
        ("with spices", "مع البهارات"),
        ("Add tomato", "أضف الطماطم"),
        ("simmer", "اتركه ينضج على نار هادئة"),
        ("Simmer", "اتركه ينضج على نار هادئة"),
        ("Warm ful", "دفّئ الفول"),
        ("with garlic, cumin, lemon", "مع الثوم والكمون والليمون"),
        ("Fry/poach egg", "اقلي/اسلق البيض نصف سلقة"),
        ("in", "في"),
        ("oil", "زيت"),
        ("with tomato and cucumber", "مع الطماطم والخيار"),
        ("cooked rice only", "أرز مطبوخ فقط"),
        ("not family pot scoop", "ليس scoop عشوائي من قدر العائلة"),
        ("Skip fried nuts/raisins garnish", "تجاوز زينة المكسرات/الزبيب المقلية"),
        ("or weigh", "أو وزّن"),
        ("Yes — weigh rice every time", "نعم — وزّن الأرز كل مرة"),
        ("Pot/microwave", "قدر/مايكروويف"),
        ("Pot for ful", "قدر للفول"),
        ("new egg preferred", "بيضة طازجة مفضّلة"),
        ("Cook ful batch", "اطبخ دفعة فول"),
        ("Ful", "فول"),
        ("egg fresh", "البيضة طازجة"),
        ("days", "أيام"),
        ("day", "يوم"),
    ]
    for a, b in reps:
        t = t.replace(a, b)
    return t


def second_pass_prose(text: str) -> str:
    # Mark sections and translate remaining English heuristically — for quality we
    # rely on per-folder handwritten maps below when available.
    return text


def main():
    updated = 0
    files = []
    for folder in FOLDERS:
        d = ROOT / folder
        files.extend(sorted(d.glob("r-*.md")))
    for f in files:
        if process_file(f):
            updated += 1
            print(f"UPDATED {f.relative_to(ROOT)}")
        else:
            print(f"SKIP    {f.relative_to(ROOT)}")
    print(f"\nTOTAL updated: {updated} / {len(files)}")


if __name__ == "__main__":
    main()
