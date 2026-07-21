# -*- coding: utf-8 -*-
"""Bulk Arabic header+prose translation for GRL/EGY/SAU recipe cards."""
from pathlib import Path
import re

ROOT = Path(r"d:\work\projects\Project-Atlas\book\part-04-recipes")

HEADER_REPLACEMENTS = [
    ("## Metadata\n", "## البيانات الوصفية\n"),
    ("## Official Tags\n", "## الوسوم الرسمية\n"),
    ("## Equipment\n", "## المعدات\n"),
    ("## Ingredients (grams · dictionary IDs)\n", "## المكونات (غرام · معرّفات القاموس)\n"),
    ("## Ingredients\n", "## المكونات\n"),
    ("## Instructions\n", "## التعليمات\n"),
    ("## Nutrition (dictionary-calculated)\n", "## التغذية (محسوبة من القاموس)\n"),
    ("## Nutrition worksheet\n", "## ورقة التغذية\n"),
    ("### Worksheet\n", "### ورقة العمل\n"),
    ("### Per serving\n", "### لكل حصة\n"),
    ("## Storage\n", "## التخزين\n"),
    ("## Reheating\n", "## إعادة التسخين\n"),
    ("## Meal Prep\n", "## تجهيز الوجبات\n"),
    ("## Chef Tips\n", "## نصائح الشيف\n"),
    ("## Substitutions\n", "## البدائل\n"),
    ("## Storage / Reheating / Meal Prep\n", "## التخزين / إعادة التسخين / تجهيز الوجبات\n"),
    ("## Chef Tips / Substitutions\n", "## نصائح الشيف / البدائل\n"),
]

LABEL_REPLACEMENTS = [
    ("**Recipe ID:**", "**معرّف الوصفة:**"),
    ("**English name:**", "**الاسم الإنجليزي:**"),
    ("**English:**", "**الاسم الإنجليزي:**"),
    ("**Category:**", "**التصنيف:**"),
    ("**Servings:**", "**الحصص:**"),
    ("**Source:**", "**المصدر:**"),
    ("**Note:**", "**ملاحظة:**"),
    ("**Use:**", "**استخدام:**"),
    ("Per serving:", "لكل حصة:"),
    ("| Field | Value |", "| الحقل | القيمة |"),
    ("| Difficulty | Easy |", "| الصعوبة | سهل |"),
    ("| Difficulty | Medium |", "| الصعوبة | متوسط |"),
    ("| Difficulty | Hard |", "| الصعوبة | صعب |"),
    ("| Cost | Budget |", "| التكلفة | اقتصادية |"),
    ("| Cost | Moderate Cost |", "| التكلفة | متوسطة |"),
    ("| Cost | Premium |", "| التكلفة | مرتفعة |"),
    ("| Active time |", "| الوقت النشط |"),
    ("| Total time |", "| الوقت الإجمالي |"),
    (" min |", " د |"),
    ("**التصنيف:** Air Fryer", "**التصنيف:** قلاية هوائية"),
    ("**التصنيف:** Grill", "**التصنيف:** شواء"),
    ("**التصنيف:** Egyptian", "**التصنيف:** مصري"),
    ("**التصنيف:** Saudi", "**التصنيف:** سعودي"),
]

# Equipment / common tokens
TOKEN = [
    ("Air fryer", "قلاية هوائية"),
    ("Grill or grill pan", "شواية أو مقلاة شواء"),
    ("Grill pan", "مقلاة شواء"),
    ("grill pan", "مقلاة شواء"),
    ("Grill basket/pan", "سلة/مقلاة شواء"),
    ("Grill ·", "شواية ·"),
    ("Grill ", "شواية "),
    ("kitchen scale", "ميزان مطبخ"),
    (" · scale", " · ميزان"),
    ("scale ·", "ميزان ·"),
    (" · tongs", " · ملقط"),
    ("tongs", "ملقط"),
    ("small bowl", "وعاء صغير"),
    ("mixing bowl", "وعاء خلط"),
    (" · bowl", " · وعاء"),
    ("Bowl ·", "وعاء ·"),
    ("bowl", "وعاء"),
    (" · skewers", " · أسياخ"),
    ("skewers ·", "أسياخ ·"),
    ("skewers", "أسياخ"),
    ("spatula", "ملعقة تقليب"),
    ("fish spatula", "ملعقة سمك"),
    ("thermometer preferred", "ميزان حرارة مفضّل"),
    ("Pot ·", "قدر ·"),
    ("pot for eggs", "قدر للبيض"),
    ("Pot ", "قدر "),
    ("food processor", "مفرمة طعام"),
    ("parchment liner optional", "بطانة ورق زبدة اختيارية"),
    ("microwave", "مايكروويف"),
]

PHRASE = [
    ("recalc", "أعد الحساب"),
    ("Recalc", "أعد الحساب"),
    ("Higher protein:", "رفع بروتين:"),
    ("Lower calorie:", "خفض سعرات:"),
    ("Budget:", "اقتصادي:"),
    ("Flavor:", "نكهة:"),
    ("same grams", "بنفس الجرامات"),
    ("same method", "بنفس الطريقة"),
    ("Fridge", "ثلاجة"),
    ("fridge", "ثلاجة"),
    ("freezer", "فريزر"),
    ("Freeze", "جمّد"),
    ("freeze", "جمّد"),
    ("days", "أيام"),
    ("day", "يوم"),
    ("mo ", "شهرًا "),
    ("months", "أشهر"),
    ("month", "شهر"),
    ("overnight", "ليلة كاملة"),
    ("Yes.", "نعم."),
    ("Yes —", "نعم —"),
    ("Yes ", "نعم "),
    ("Excellent", "ممتاز"),
    ("Immediate", "فورًا"),
    ("Not daily", "ليس يوميًا"),
    ("Not daily default", "ليس افتراضيًا يوميًا"),
    ("Gentle.", "بلطف."),
    ("Gentle", "بلطف"),
    ("Brief only.", "باختصار فقط."),
    ("Quick sear only.", "تحمير سريع فقط."),
    ("Quick grill.", "شواء سريع."),
    ("Veg only.", "الخضار فقط."),
    ("This recipe.", "هذه الوصفة."),
    ("Batch grill", "اشوِ دفعة"),
    ("breasts", "صدور"),
    ("Coat chicken", "غطِّ الدجاج"),
    ("Rest ", "أرح "),
    ("rest ", "أرح "),
    ("Serve ", "قدّم "),
    ("serve", "قدّم"),
    ("Marinate", "تتبّل"),
    ("marinate", "تتبّل"),
    ("Grill ", "اشوِ "),
    ("grill ", "اشوِ "),
    ("Season ", "تبّل "),
    ("season ", "تبّل "),
    ("Toss ", "قلّب "),
    ("Mix ", "اخلط "),
    ("Warm ", "دفّئ "),
    ("Oil ", "زيت "),
    ("oil ", "زيت "),
    ("flip once", "اقلب مرة"),
    ("Flip", "اقلب"),
    ("flip", "اقلب"),
    ("turning", "مع التقليب"),
    ("until cooked through", "حتى ينضج بالكامل"),
    ("until opaque", "حتى يصبح معتمًا"),
    ("medium-high", "حرارة متوسطة-عالية"),
    ("min/side", "د/جانب"),
    ("per side", "لكل جانب"),
    ("cooked", "مطبوخ"),
    ("raw", "نيء"),
    ("leftover", "متبقٍ"),
    ("leftovers", "بقايا"),
]


def transform(text: str) -> str:
    for a, b in HEADER_REPLACEMENTS:
        text = text.replace(a, b)
    for a, b in LABEL_REPLACEMENTS:
        text = text.replace(a, b)
    # Metadata compact lines like: Easy · Budget · Active 3 · Total 3
    text = re.sub(
        r"^Easy · Budget · Active (\d+) · Total (\d+)$",
        r"سهل · اقتصادية · نشط \1 · إجمالي \2",
        text,
        flags=re.M,
    )
    text = re.sub(
        r"^Easy · Moderate Cost · Active (\d+) · Total (\d+)$",
        r"سهل · متوسطة · نشط \1 · إجمالي \2",
        text,
        flags=re.M,
    )
    text = re.sub(
        r"^Medium · Budget · Active (\d+) · Total (\d+)$",
        r"متوسط · اقتصادية · نشط \1 · إجمالي \2",
        text,
        flags=re.M,
    )
    text = re.sub(
        r"^Medium · Moderate Cost · Active (\d+) · Total (\d+)$",
        r"متوسط · متوسطة · نشط \1 · إجمالي \2",
        text,
        flags=re.M,
    )
    text = re.sub(
        r"^Easy · Premium · Active (\d+) · Total (\d+)$",
        r"سهل · مرتفعة · نشط \1 · إجمالي \2",
        text,
        flags=re.M,
    )
    # Servings on compact header lines
    text = re.sub(r" · Servings: (\d+)", r" · الحصص: \1", text)
    text = re.sub(r" · Emergency ", " · طوارئ ", text)

    for a, b in TOKEN:
        text = text.replace(a, b)
    for a, b in PHRASE:
        text = text.replace(a, b)
    return text


def main():
    folders = ["grill", "egyptian", "saudi"]
    updated = 0
    total = 0
    for folder in folders:
        for path in sorted((ROOT / folder).glob("r-*.md")):
            total += 1
            raw = path.read_text(encoding="utf-8")
            # Skip if already Arabic headers
            if "## البيانات الوصفية" in raw or "## التعليمات" in raw:
                print(f"SKIP {path.name}")
                continue
            new = transform(raw)
            if new != raw:
                path.write_text(new, encoding="utf-8")
                updated += 1
                print(f"OK   {folder}/{path.name}")
            else:
                print(f"SAME {folder}/{path.name}")
    print(f"Updated {updated}/{total}")


if __name__ == "__main__":
    main()
