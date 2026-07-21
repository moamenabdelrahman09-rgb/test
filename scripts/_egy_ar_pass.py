# -*- coding: utf-8 -*-
"""Complete Arabic translation pass for remaining EGY recipes (headers + prose)."""
from pathlib import Path
import re

EGY = Path(r"d:\work\projects\Project-Atlas\book\part-04-recipes\egyptian")

HEADERS = [
    ("## Official Tags\n", "## الوسوم الرسمية\n"),
    ("## Equipment\n", "## المعدات\n"),
    ("## Ingredients (grams · dictionary IDs)\n", "## المكونات (غرام · معرّفات القاموس)\n"),
    ("## Ingredients\n", "## المكونات\n"),
    ("## Instructions\n", "## التعليمات\n"),
    ("## Nutrition (dictionary-calculated)\n", "## التغذية (محسوبة من القاموس)\n"),
    ("## Nutrition worksheet\n", "## ورقة التغذية\n"),
    ("## Storage\n", "## التخزين\n"),
    ("## Reheating\n", "## إعادة التسخين\n"),
    ("## Meal Prep\n", "## تجهيز الوجبات\n"),
    ("## Chef Tips\n", "## نصائح الشيف\n"),
    ("## Substitutions\n", "## البدائل\n"),
    ("## Storage / Reheating / Meal Prep\n", "## التخزين / إعادة التسخين / تجهيز الوجبات\n"),
    ("## Chef Tips / Substitutions\n", "## نصائح الشيف / البدائل\n"),
]

LABELS = [
    ("**Recipe ID:**", "**معرّف الوصفة:**"),
    ("**English name:**", "**الاسم الإنجليزي:**"),
    ("**Category:** Egyptian", "**التصنيف:** مصري"),
    ("**Servings:**", "**الحصص:**"),
    ("**Source:**", "**المصدر:**"),
    ("Per serving:", "لكل حصة:"),
    ("| Field | Value |", "| الحقل | القيمة |"),
    ("| Difficulty | Easy |", "| الصعوبة | سهل |"),
    ("| Difficulty | Medium |", "| الصعوبة | متوسط |"),
    ("| Cost | Budget |", "| التكلفة | اقتصادية |"),
    ("| Cost | Moderate Cost |", "| التكلفة | متوسطة |"),
    ("| Cost | Premium |", "| التكلفة | مرتفعة |"),
    ("| Active time |", "| الوقت النشط |"),
    ("| Total time |", "| الوقت الإجمالي |"),
    (" min |", " د |"),
    (" · Servings: ", " · الحصص: "),
]

EQ = [
    ("Air fryer · scale · processor", "قلاية هوائية · ميزان · مفرمة"),
    ("Air fryer · scale", "قلاية هوائية · ميزان"),
    ("Oven/air fryer for bread · pot · scale", "فرن/قلاية هوائية للخبز · قدر · ميزان"),
    ("Oven/grill · scale · bowl", "فرن/شواية · ميزان · وعاء"),
    ("Oven tray · scale", "صينية فرن · ميزان"),
    ("Oven dish · scale · spoon", "صينية فرن · ميزان · ملعقة"),
    ("Oven · scale · pan", "فرن · ميزان · مقلاة"),
    ("Oven · scale", "فرن · ميزان"),
    ("Processor/bowl · grill pan · scale", "مفرمة/وعاء · مقلاة شواء · ميزان"),
    ("Microwave/pot · scale", "مايكروويف/قدر · ميزان"),
    ("Grill · skewers · scale", "شواية · أسياخ · ميزان"),
    ("Grill or oven · scale", "شواية أو فرن · ميزان"),
    ("Pot · oven/AF for kofta · scale", "قدر · فرن/قلاية للكفتة · ميزان"),
    ("Pot · pan · scale", "قدر · مقلاة · ميزان"),
    ("Pot · scale", "قدر · ميزان"),
    ("Pots · scale", "قدور · ميزان"),
    ("Pan · pot · scale", "مقلاة · قدر · ميزان"),
    ("Skillet · scale", "مقلاة · ميزان"),
    ("Bowl · scale", "وعاء · ميزان"),
]

# Per-file instruction / storage / tips bodies (exact English → Arabic)
PROSE = {
    "r-002-light-chicken-molokhia.md": [
        ("1. Poach/simmer chicken in water with salt until done · shred.  \n2. Sauté garlic in oil · add molokhia + broth · simmer.  \n3. Return chicken · serve with weighed rice.",
         "1. اسلق/أنضج الدجاج في ماء وملح حتى ينضج · فرّمه.  \n2. قلِّ الثوم في الزيت · أضف الملوخية + المرق · اتركها تنضج.  \n3. أعد الدجاج · قدّم مع أرز موزون."),
    ],
    "r-003-light-koshari.md": [
        ("1. Warm rice, lentils, pasta, chickpeas weighed.  \n2. Cook sauce with garlic, cumin, vinegar, onion browned in oil.  \n3. Assemble one plate only — no free refills.",
         "1. دفّئ الأرز والعدس والمعكرونة والحمص موزونين.  \n2. اطبخ الصلصة مع الثوم والكمون والخل والبصل المحمّر في الزيت.  \n3. جمّع صحنًا واحدًا فقط — بلا إعادة تعبئة حرة."),
    ],
    "r-004-egyptian-kofta.md": [
        ("1. Mix kofta · form · oil lightly.  \n2. Grill/bake 190°C until done.  \n3. Salad tomato + yogurt.",
         "1. اخلط الكفتة · شكّل · زيّت بخفة.  \n2. اشوِ/اخبز على 190°م حتى تنضج.  \n3. سلطة طماطم + زبادي."),
    ],
    "r-005-light-stuffed-zucchini.md": [
        ("1. Hollow zucchini · mix filling chicken, rice, onion, spices, 3 g oil.  \n2. Stuff · sauce + remaining oil · bake 180°C ~35 min.",
         "1. فرّغ الكوسة · اخلط الحشوة دجاج وأرز وبصل وتوابل و3 غ زيت.  \n2. احشِ · صلصة + باقي الزيت · اخبز 180°م ≈35 د."),
        ("3 days.", "3 أيام."),
        ("Oven 160°C.", "فرن 160°م."),
        ("Stuff day ahead.", "احشِ قبل بيوم."),
        ("Less rice than classic mahshi.", "أرز أقل من المحشي التقليدي."),
        ("CH004 → BF001 120 g", "CH004 → BF001 120 غ"),
    ],
    "r-006-chicken-okra.md": [
        ("Simmer chicken with onion/garlic/oil · add okra + tomato sauce + water · cook until tender.",
         "أنضج الدجاج مع بصل/ثوم/زيت · أضف بامية + صلصة طماطم + ماء · اطبخ حتى تلين."),
        ("3d · pot · freezes well", "3 أيام · قدر · يتجمّد جيدًا"),
        ("No fried okra oil bath · CH001→TK001", "بلا حمام زيت لبامية مقلية · CH001→TK001"),
    ],
    "r-007-light-mesaka.md": [
        ("1. Roast eggplant with 5 g oil (or use ARF-024 method).  \n2. Cook chicken mince with onion/garlic/sauce/remaining oil.  \n3. Layer · bake 15 min 180°C. No béchamel.",
         "1. اشوِ الباذنجان مع 5 غ زيت (أو طريقة ARF-024).  \n2. اطبخ مفروم الدجاج مع بصل/ثوم/صلصة/باقي الزيت.  \n3. طبّق · اخبز 15 د على 180°م. بلا بشاميل."),
        ("3d · oven · yes", "3 أيام · فرن · نعم"),
        ("DY003 40 g dollop optional (+29 kcal) · CH004→TK002", "DY003 40 غ اختياري (+29 سعرة) · CH004→TK002"),
    ],
    "r-008-light-sayadieh.md": [
        ("1. Brown onion in oil · set rice cooking with spices/water as needed for 120 g cooked yield (start from dry ~40 g if preferred — log cooked weight).  \n2. Pan-cook/bake fish · plate on rice · lemon.",
         "1. حمّر البصل في الزيت · حضّر الأرز مع البهارات/الماء ليعطي 120 غ مطبوخ (ابدأ جافًا ≈40 غ إن فضّلت — سجّل الوزن المطبوخ).  \n2. اطبخ/اخبز السمك · قدّم على الأرز · ليمون."),
        ("2d · gentle · rice+fish day-of best", "يومان · بلطف · أرز+سمك أفضل نفس اليوم"),
        ("FH001→FH002", "FH001→FH002"),
    ],
    "r-009-lentil-soup-chicken.md": [
        ("Cook red lentils with veg/water until soft · blend optional · add cooked shredded chicken · lemon cumin.",
         "اطبخ العدس الأحمر مع خضار/ماء حتى يلين · اهرسه اختياريًا · أضف دجاج مطبوخ مفروم · ليمون وكمون."),
        ("4d · pot · freezes", "4 أيام · قدر · يتجمّد"),
        ("Classic without chicken is lower protein — keep chicken for handbook target", "الكلاسيكي بلا دجاج أقل بروتينًا — أبقِ الدجاج لهدف الدليل"),
    ],
    "r-010-taameya-airfry.md": [
        ("Pulse · form · oil · air-fry 190°C 12–14 min · yogurt side.",
         "اهرس نبضات · شكّل · زيّت · اقلي هوائيًا 190°م 12–14 د · زبادي جانبي."),
        ("3d · AF reheat · freeze raw", "3 أيام · أعِد التسخين بقلاية · جمّد نيئًا"),
        ("No deep fry · related ARF-011", "بلا قلي عميق · ذو صلة ARF-011"),
    ],
    "r-011-light-chicken-fatteh.md": [
        ("1. Cook chicken · shred.  \n2. Crisp bread pieces 30 g only.  \n3. Garlic yogurt + dilute tahini 8 g with lemon/water · assemble layers once.",
         "1. اطبخ الدجاج · فرّمه.  \n2. قرمش الخبز 30 غ فقط.  \n3. زبادي ثوم + خفّف طحينة 8 غ بليمون/ماء · جمّع الطبقات مرة واحدة."),
        ("Assemble before eating · components 3d", "جمّع قبل الأكل · المكوّنات 3 أيام"),
        ("Classic fried bread omitted · SA004 weigh strictly", "خبز مقلي تقليدي محذوف · وزّن SA004 بدقة"),
    ],
    "r-012-rice-vermicelli-chicken.md": [
        ("Toast orzo/vermicelli in 3 g oil · add rice path to yield 140 g cooked rice OR combine cooked rice 140 with toasted RI008 cooked into it · cook chicken separately with remaining oil · plate weighed.",
         "حمّص الشعيرية في 3 غ زيت · أضف مسار أرز ليعطي 140 غ مطبوخ أو ادمج أرز مطبوخ 140 مع RI008 محمّص مطبوخ معه · اطبخ الدجاج منفصلًا بباقي الزيت · صحّن موزونًا."),
        ("3d · pot · yes", "3 أيام · قدر · نعم"),
        ("Lower rice 100 g if cutting carbs", "خفّض الأرز إلى 100 غ إن قلّلت الكارب"),
    ],
    "r-013-tuna-tahini-salad.md": [
        ("Whisk tahini lemon water · mix tuna veg · serve cold.",
         "اخفق طحينة وليمون وماء · اخلط تونة وخضار · قدّم باردًا."),
        ("≤24h · no · sauce separate", "≤24 س · لا · الصوص منفصل"),
        ("Tahini grams locked", "جرامات الطحينة ثابتة"),
    ],
    "r-014-egyptian-shish-tawook.md": [
        ("Marinate · skewer with pepper · grill · serve.",
         "تتبّل · سيّخ مع فلفل · اشوِ · قدّم."),
        ("3d · grill pan · marinate overnight", "3 أيام · مقلاة شواء · تتبّل ليلة"),
        ("Related GRL-002", "ذو صلة GRL-002"),
    ],
    "r-015-office-ful-egg.md": [
        ("Warm ful · pack with boiled eggs and salad · oil lemon cumin on ful.",
         "دفّئ الفول · عبّئ مع بيض مسلوق وسلطة · زيت وليمون وكمون على الفول."),
        ("1–2d · ful only · eggs ahead", "1–2 يوم · فول فقط · بيض مسبق"),
        ("Skip baladi bread unless weighed", "تجاوز العيش البلدي إلا إن وُزن"),
    ],
    "r-016-turkey-molokhia.md": [
        ("Same method as EGY-002 with turkey breast.",
         "نفس طريقة EGY-002 بصدر ديك رومي."),
        ("3d · pot · yes", "3 أيام · قدر · نعم"),
        ("Leaner than chicken thigh classic", "أقل دهنًا من فخذ الدجاج الكلاسيكي"),
    ],
    "r-017-stuffed-peppers.md": [
        ("Stuff peppers with chicken/rice mix · sauce · bake 180°C ~35 min.",
         "احشِ الفلفل بخليط دجاج/أرز · صلصة · اخبز 180°م ≈35 د."),
        ("3d · oven · yes", "3 أيام · فرن · نعم"),
        ("Less rice than classic", "أرز أقل من الكلاسيكي"),
    ],
    "r-018-eggs-tomato-chicken.md": [
        ("Cook sauce veg · add shredded cooked chicken · crack eggs+whites · cover until set.",
         "اطبخ صوص الخضار · أضف دجاج مطبوخ مفروم · اكسر البيض+البياض · غطِّ حتى يتماسك."),
        ("Best fresh · sauce prep ahead", "الأفضل طازجًا · الصلصة مسبقًا"),
        ("Bread only if weighed 30 g RI010", "خبز فقط إن وُزن 30 غ RI010"),
    ],
    "r-019-white-bean-chicken.md": [
        ("Simmer all until thick · portion one bowl.",
         "اترك الكل ينضج حتى يثخن · حصة وعاء واحد."),
        ("4d · pot · freezes", "4 أيام · قدر · يتجمّد"),
        ("No deep-fried bread garnish", "بلا زينة خبز مقلي عميق"),
    ],
    "r-020-cucumber-yogurt-salad.md": [
        ("Mix all · chill optional.",
         "اخلط الكل · تبريد اختياري."),
        ("1d · no · same day", "يوم واحد · لا · نفس اليوم"),
        ("Raise P with EG003", "ارفع البروتين بـ EG003"),
    ],
    "r-021-garlic-shrimp-alex.md": [
        ("Sauté garlic in oil · shrimp until done · lemon chili parsley · tomato side.",
         "قلِّ الثوم في الزيت · الجمبري حتى ينضج · ليمون وفلفل حار وبقدونس · طماطم جانبية."),
        ("≤1d · brief · thaw shrimp ahead", "≤ يوم · باختصار · أذِب الجمبري مسبقًا"),
        ("No butter bath", "بلا حمام زبدة"),
    ],
    "r-022-hummus-chicken-plate.md": [
        ("1. Blend hummus ingredients smooth.  \n2. Grill chicken separately.  \n3. Plate hummus + chicken + cucumber — no unweighted pita.",
         "1. اخلط مكوّنات الحمص ناعمة.  \n2. اشوِ الدجاج منفصلًا.  \n3. صحّن حمص + دجاج + خيار — بلا خبز غير موزون."),
        ("Hummus 3d · chicken 3d · assemble later", "حمص 3 أيام · دجاج 3 أيام · جمّع لاحقًا"),
        ("Pita RI010 30 g only if logged", "خبز RI010 30 غ فقط إن سُجّل"),
    ],
    "r-023-bulgur-chicken.md": [
        ("Cook/warm bulgur to 160 g cooked · sauté onion tomato · grill/pan chicken · combine.",
         "اطبخ/دفّئ البرغل إلى 160 غ مطبوخ · قلِّ بصل وطماطم · اشوِ/اقلِ الدجاج · اجمع."),
        ("3d · pot · yes", "3 أيام · قدر · نعم"),
        ("Bulgur > white rice fiber", "برغل > أرز أبيض للألياف"),
    ],
    "r-024-lentil-rice-chicken.md": [
        ("Assemble heated components · onion in oil · sauce drizzle.",
         "جمّع المكوّنات المسخّنة · بصل في الزيت · رشة صلصة."),
        ("3d · yes · prep bowls", "3 أيام · نعم · جهّز أوعية"),
        ("Higher protein than plain koshari EGY-003", "بروتين أعلى من كشري عادي EGY-003"),
    ],
    "r-025-cumin-potato-chicken.md": [
        ("Roast potato+chicken with oil/spices 200°C until done · yogurt cucumber side.",
         "اشوِ بطاطس+دجاج مع زيت/توابل على 200°م حتى ينضج · زبادي وخيار جانبي."),
        ("3d · oven · yes", "3 أيام · فرن · نعم"),
        ("Air fryer OK (ARF cross-method)", "قلاية هوائية مقبولة (طريقة مشتركة مع ARF)"),
    ],
    "r-026-baba-ghanoush-chicken.md": [
        ("1. Roast eggplant soft · scoop flesh · mix tahini lemon garlic 3 g oil.  \n2. Grill chicken with 2 g oil.  \n3. Plate.",
         "1. اشوِ الباذنجان لينًا · افرغه · اخلط طحينة وليمون وثوم و3 غ زيت.  \n2. اشوِ الدجاج مع 2 غ زيت.  \n3. صحّن."),
        ("Dip 3d · chicken 3d", "الغمس 3 أيام · الدجاج 3 أيام"),
        ("No mayo · tahini weighed", "بلا مايونيز · طحينة موزونة"),
    ],
    "r-027-zucchini-turkey-kofta.md": [
        ("Form small turkey kofta · bake/AF · simmer zucchini in sauce · combine.",
         "شكّل كفتة رومي صغيرة · اخبز/اقلي هوائيًا · أنضج الكوسة في الصلصة · اجمع."),
        ("3d · pot · yes", "3 أيام · قدر · نعم"),
        ("TK002→BF001", "TK002→BF001"),
    ],
    "r-028-taameya-bowl.md": [
        ("Make taameya as EGY-010 · serve bowl with salad + yogurt · optional RI010 25 g only if added to worksheet.",
         "اصنع طعمية كـ EGY-010 · قدّم وعاء مع سلطة + زبادي · RI010 25 غ اختياري فقط إن أُضيف لورقة العمل."),
        ("3d taameya · salad day-of", "طعمية 3 أيام · سلطة يوم الأكل"),
        ("Related EGY-010", "ذو صلة EGY-010"),
        ("Use same falafel base as EGY-010 without counting twice — ingredients:",
         "استخدم نفس أساس الفلافل كـ EGY-010 دون حساب مضاعف — المكوّنات:"),
    ],
    "r-029-lentil-mush-chicken.md": [
        ("Cook lentils to soft mash · top with pan chicken strips · lemon cumin.",
         "اطبخ العدس لهرس طري · ضع فوقه شرائح دجاج من المقلاة · ليمون وكمون."),
        ("3d · pot · yes", "3 أيام · قدر · نعم"),
        ("Comfort bowl without fried onions bath", "وعاء مريح بلا حمام بصل مقلي"),
    ],
    "r-030-emergency-tuna-ful.md": [
        ("Combine drained tuna + ful + lemon cumin oil · cucumber if available · log as emergency.",
         "اجمع تونة مصفاة + فول + ليمون وكمون وزيت · خيار إن توفر · سجّل كطوارئ."),
        ("Immediate after opening cans", "فورًا بعد فتح العلب"),
        ("Not daily default", "ليس افتراضيًا يوميًا"),
        ("Easy · Budget · Active 5 · Total 5", "سهل · اقتصادية · نشط 5 · إجمالي 5"),
    ],
}


def transform(text: str, name: str) -> str:
    for a, b in HEADERS:
        text = text.replace(a, b)
    for a, b in LABELS:
        text = text.replace(a, b)
    for a, b in EQ:
        text = text.replace(a, b)
    # compact metadata lines
    text = re.sub(r"^Easy · Budget · Active (\d+) · Total (\d+)$", r"سهل · اقتصادية · نشط \1 · إجمالي \2", text, flags=re.M)
    text = re.sub(r"^Easy · Moderate Cost · Active (\d+) · Total (\d+)$", r"سهل · متوسطة · نشط \1 · إجمالي \2", text, flags=re.M)
    text = re.sub(r"^Medium · Budget · Active (\d+) · Total (\d+)$", r"متوسط · اقتصادية · نشط \1 · إجمالي \2", text, flags=re.M)
    text = re.sub(r"^Medium · Moderate Cost · Active (\d+) · Total (\d+)$", r"متوسط · متوسطة · نشط \1 · إجمالي \2", text, flags=re.M)
    for a, b in PROSE.get(name, []):
        text = text.replace(a, b)
    return text


def main():
    n = 0
    for path in sorted(EGY.glob("r-*.md")):
        if path.name == "r-001-ful-medames-egg.md":
            continue
        raw = path.read_text(encoding="utf-8")
        new = transform(raw, path.name)
        if new != raw:
            path.write_text(new, encoding="utf-8")
            n += 1
            print("OK", path.name)
        else:
            print("NOCHANGE", path.name)
    print("updated", n)


if __name__ == "__main__":
    main()
