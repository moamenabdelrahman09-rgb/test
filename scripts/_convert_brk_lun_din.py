#!/usr/bin/env python3
"""One-shot BRK/LUN/DIN dictionary nutrition conversion. Delete after use."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"d:/work/projects/Project-Atlas")
MASTER = ROOT / "dictionary" / "MASTER.md"
RECIPES = ROOT / "book" / "part-04-recipes"
INDEX = ROOT / "book" / "recipe-index.md"

def load_master():
    m = {}
    for line in MASTER.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| ID") or line.startswith("|----"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 9:
            continue
        rid = parts[0]
        if not re.match(r"^[A-Z]{2,5}\d{3}$", rid):
            continue
        m[rid] = {
            "en": parts[1],
            "ar": parts[2],
            "state": parts[3],
            "kcal": float(parts[4]),
            "p": float(parts[5]),
            "c": float(parts[6]),
            "f": float(parts[7]),
            "fib": float(parts[8]),
        }
    return m

MASTER_D = load_master()

def rmacro(x: float, force_1d: bool = False) -> str:
    if force_1d or abs(x) < 10:
        return f"{x:.1f}"
    return str(int(round(x)))

def rkcal(x: float) -> int:
    return int(round(x))

def contrib(rid: str, g: float):
    d = MASTER_D[rid]
    s = g / 100.0
    return {
        "id": rid,
        "g": g,
        "kcal": d["kcal"] * s,
        "p": d["p"] * s,
        "c": d["c"] * s,
        "f": d["f"] * s,
        "fib": d["fib"] * s,
        "en": d["en"],
        "state": d["state"],
    }

def sheet(ings: list[tuple[str, float]], servings: float = 1.0):
    rows = [contrib(i, g) for i, g in ings]
    tot = {k: sum(r[k] for r in rows) for k in ("g", "kcal", "p", "c", "f", "fib")}
    per = {k: tot[k] / servings for k in tot}
    return rows, tot, per

def fmt_sheet(rows, tot, per, servings: float):
    lines = ["| ID | g | kcal | P | C | F | Fib |", "|----|--:|-----:|--:|--:|--:|----:|"]
    for r in rows:
        lines.append(
            f"| {r['id']} | {rmacro(r['g'], True) if r['g'] != int(r['g']) else int(r['g'])} | "
            f"{rkcal(r['kcal'])} | {rmacro(r['p'], True)} | {rmacro(r['c'], True)} | "
            f"{rmacro(r['f'], True)} | {rmacro(r['fib'], True)} |"
        )
    label = "**المجموع**" if servings == 1 else "**الدفعة**"
    lines.append(
        f"| {label} | {int(round(tot['g']))} | **{rkcal(tot['kcal'])}** | **{rmacro(tot['p'], True)}** | "
        f"**{rmacro(tot['c'], True)}** | **{rmacro(tot['f'], True)}** | **{rmacro(tot['fib'], True)}** |"
    )
    div = f"÷{servings:g}" if servings != 1 else "÷1"
    lines += [
        "",
        f"### لكل حصة ({div})",
        "| kcal | P | C | F | Fiber | Serving g |",
        "|-----:|--:|--:|--:|------:|----------:|",
        f"| {rkcal(per['kcal'])} | {rmacro(per['p'])} | {rmacro(per['c'])} | {rmacro(per['f'])} | "
        f"{rmacro(per['fib'])} | {int(round(per['g']))} |",
        "",
        "**المصدر:** dictionary/MASTER.md",
    ]
    return "\n".join(lines), rkcal(per["kcal"]), rmacro(per["p"]), per

def ing_table(ings: list[tuple[str, float]]):
    lines = ["| ID | State | g |", "|----|-------|--:|"]
    for rid, g in ings:
        d = MASTER_D[rid]
        gfmt = int(g) if float(g) == int(g) else g
        lines.append(f"| {rid} {d['en']} | {d['state']} | {gfmt} |")
    return "\n".join(lines)


def card(
    rid: str,
    title_ar: str,
    en_name: str,
    cat_ar: str,
    tags: str,
    difficulty: str,
    cost: str,
    active: str,
    total: str,
    equipment: str,
    ings: list[tuple[str, float]],
    instructions: str,
    storage: str,
    reheat: str,
    prep: str,
    tips: str,
    subs: str,
    servings: float = 1.0,
    blurb: str = "",
):
    rows, tot, per = sheet(ings, servings)
    nutr, kcal, prot, _ = fmt_sheet(rows, tot, per, servings)
    hero = "> **Hero:** [PLACEHOLDER]"
    meta = (
        f"**معرّف الوصفة:** `{rid}`  \n"
        f"**الاسم الإنجليزي:** {en_name}  \n"
        f"**التصنيف:** {cat_ar} · **الحصص:** {servings:g}\n"
    )
    body = f"""# {rid} — {title_ar}

{meta}
{hero}

## البيانات الوصفية
| الصعوبة | {difficulty} | التكلفة | {cost} | النشط | {active} | الإجمالي | {total} |

## الوسوم الرسمية
{tags}

## المعدات
{equipment}
"""
    if blurb:
        body += f"\n{blurb}\n"
    body += f"""
## المكونات (غرام · معرّفات القاموس)
{ing_table(ings)}

## التعليمات
{instructions}

## التغذية (محسوبة من القاموس)
{nutr}

## التخزين
{storage}

## إعادة التسخين
{reheat}

## تجهيز مسبق
{prep}

## نصائح الشيف
{tips}

## بدائل
{subs}
"""
    return body.strip() + "\n", kcal, prot


# --- Recipe definitions: (folder, filename, card kwargs without writing) ---
# Each entry: path_key, old_kcal, builder returns (text, new_kcal, new_p)

RECIPES_DEF = []

def add(folder, fname, old_kcal, **kw):
    text, kcal, prot = card(**kw)
    RECIPES_DEF.append(
        {
            "path": RECIPES / folder / fname,
            "id": kw["rid"],
            "old_kcal": old_kcal,
            "new_kcal": kcal,
            "new_p": prot,
            "text": text,
            "name": kw["title_ar"],
        }
    )


# ===================== BREAKFAST =====================
T_BRK = "`Breakfast` · `High Protein` · `Halal`"

add(
    "breakfast",
    "r-001-greek-yogurt-berry-almond.md",
    390,
    rid="BRK-001",
    title_ar="وعاء زبادي يوناني بالتوت واللوز",
    en_name="Greek Yogurt Berry Almond Bowl",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Dairy` · `Quick` · `Moderate Cost`",
    difficulty="سهل",
    cost="متوسط",
    active="5 د",
    total="5 د",
    equipment="وعاء · ميزان · ملعقة",
    ings=[("DY001", 200), ("FR004", 100), ("NT001", 15), ("SD001", 8), ("SP005", 1)],
    instructions="1. وزّن الزبادي في الوعاء.\n2. أضف التوت والبذور والقرفة.\n3. وزّن اللوز فوق الوجه — لا تأخذ من الكيس مباشرة.\n4. كل فورًا أو غلّف للطريق 1–2 ساعة مبرّدًا.",
    storage="يُفضَّل فورًا. إن جُهّز: ثلاجة ≤ 12 ساعة؛ اللوز يُضاف قبل الأكل حتى لا يلين.",
    reheat="لا يُسخَّن.",
    prep="يمكن وزن الزبادي والتوت مساءً؛ المكسرات منفصلة.",
    tips="ليمون مبشور خفيف بدل زيادة العسل. توت مجمد أرخص غالبًا.",
    subs="DY001 → DY011 بنفس الوزن · NT001 → NT003 بنفس الوزن.",
    blurb="إفطار بارد جاهز في دقائق: زبادي كثيف، توت، ولوز موزون.",
)

add(
    "breakfast",
    "r-002-eggwhite-spinach-omelette.md",
    320,
    rid="BRK-002",
    title_ar="أومليت بياض وسبانخ مع بيضة كاملة",
    en_name="Egg White Spinach Omelette",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Quick` · `Contains Eggs` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="13 د",
    equipment="مقلاة غير لاصقة · ميزان · خفاقة",
    ings=[("EG002", 120), ("EG001", 55), ("VG008", 60), ("OL001", 5), ("SP001", 1), ("SP003", 1)],
    instructions="1. وزّن الزيت في المقلاة على نار متوسطة.\n2. ذبل السبانخ دقيقة.\n3. اخفق البياض مع البيضة والتوابل؛ صبّ على السبانخ.\n4. اطوِ عندما يتماسك دون حرق (6–8 د).\n5. قدّم فورًا.",
    storage="ثلاجة يوم واحد بإحكام.",
    reheat="مقلاة دقيقة — الأفضل طازجًا.",
    prep="يمكن وزن البياض والتوابل مسبقًا.",
    tips="فطر VG009 50 غ إضافي بلا زيت يرفع الحجم.",
    subs="VG008 → VG002 · أضف DY003 30 غ على الوجه بعد الإطفاء لرفع البروتين.",
)

add(
    "breakfast",
    "r-003-overnight-oats-yogurt.md",
    420,
    rid="BRK-003",
    title_ar="شوفان ليلي بزبادي يوناني",
    en_name="Overnight Oats Greek Yogurt",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Dairy` · `Meal Prep` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="8 د",
    total="8 د + تبريد ليلي",
    equipment="علبة محكمة · ميزان · ملعقة",
    ings=[("RI005", 50), ("DY001", 150), ("DY004", 80), ("SD001", 8), ("FR002", 80), ("SP005", 1)],
    instructions="1. اخلط الشوفان والزبادي والحليب والبذور والقرفة.\n2. برد ليلة في الثلاجة.\n3. صباحًا أضف الموز الموزون وكُل.",
    storage="ثلاجة حتى 36 ساعة.",
    reheat="لا يلزم — يمكن تدفئة خفيفة دون غلي.",
    prep="التجهيز مساءً هو الأصل.",
    tips="يمكن إضافة SA006 5 غ كاكاو غير محلى.",
    subs="FR002 → FR001 بنفس الوزن · DY004 → WT001 مع رفع DY001 إلى 180 غ.",
)

add(
    "breakfast",
    "r-004-scrambled-eggs-toast.md",
    410,
    rid="BRK-004",
    title_ar="بيض مخفوق على توست موزون",
    en_name="Scrambled Eggs on Weighed Toast",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Quick` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="13 د",
    equipment="مقلاة · ميزان · محمصة",
    ings=[("EG001", 110), ("EG002", 60), ("RI010", 50), ("OL001", 4), ("VG005", 80), ("SP001", 1)],
    instructions="1. وزن الخبز؛ حمّصه.\n2. اخفق البيض والبياض.\n3. اطبخ الزيت ثم البيض.\n4. قدّم مع طماطم طازجة.",
    storage="يُفضل فورًا.",
    reheat="لا يُنصح — حضّر طازجًا.",
    prep="قطع الطماطم مسبقًا.",
    tips="بابريكا مدخنة للنكهة بلا زيت إضافي.",
    subs="RI010 → تحقق ملصق توست 50 غ.",
)

add(
    "breakfast",
    "r-005-cottage-cucumber-tomato.md",
    280,
    rid="BRK-005",
    title_ar="جبن قريش وخيار وطماطم",
    en_name="Cottage Cucumber Tomato Bowl",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Dairy` · `Quick` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="5 د",
    equipment="وعاء · ميزان",
    ings=[("DY003", 200), ("VG006", 120), ("VG005", 100), ("OL001", 3), ("SP001", 1)],
    instructions="1. وزّن الكل.\n2. قطّع الخضار.\n3. اخلط برفق.\n4. كل فورًا.",
    storage="الخضار مقطعة منفصلة إن جهّزت مساءً.",
    reheat="لا.",
    prep="نعم — القريش والخضار منفصلة.",
    tips="ليمون بدل زيادة الزيت.",
    subs="DY003 → DY001 بنفس الوزن.",
)

add(
    "breakfast",
    "r-006-oat-protein-pancakes.md",
    450,
    rid="BRK-006",
    title_ar="بان كيك شوفان عالي البروتين",
    en_name="High Protein Oat Pancakes",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Contains Dairy` · `Moderate Cost`",
    difficulty="متوسط",
    cost="متوسط",
    active="10 د",
    total="22 د",
    equipment="مقلاة · مطحنة/خلاط · ميزان",
    ings=[
        ("RI005", 50),
        ("EG001", 55),
        ("EG002", 60),
        ("DY001", 80),
        ("BW001", 3),
        ("OL001", 4),
        ("SP005", 1),
        ("FR004", 60),
    ],
    instructions="1. اطحن الشوفان.\n2. اخلط الكل ما عدا التوت.\n3. اطبخ على مقلاة مدهونة بالـ4 غ.\n4. قدّم مع التوت.",
    storage="ثلاجة يومين مطبوخًا؛ يمكن تجميد.",
    reheat="محمصة أو مقلاة جافة.",
    prep="اطحن الشوفان مسبقًا.",
    tips="لا تزيد الزيت بين الوجبات.",
    subs="FR004 → FR002 بنفس الوزن.",
)

add(
    "breakfast",
    "r-007-tuna-cucumber-toast.md",
    360,
    rid="BRK-007",
    title_ar="توست تونة وخيار",
    en_name="Tuna Cucumber Toast",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Quick` · `Office Friendly` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="5 د",
    equipment="وعاء · ميزان",
    ings=[("FH003", 120), ("RI010", 45), ("VG006", 80), ("DY001", 40), ("FR005", 5), ("SP002", 1)],
    instructions="1. صفِّ التونة.\n2. اخلط مع الزبادي والليمون.\n3. وزّع على الخبز مع خيار.",
    storage="التونة المخلوطة ≤ يوم ثلاجة بلا خبز.",
    reheat="لا.",
    prep="نعم للمكتب.",
    tips="تونة بالماء لا الزيت.",
    subs="RI010 → أوراق خس VG007 إن عدّلت كارب اليوم.",
)

add(
    "breakfast",
    "r-008-light-shakshuka.md",
    380,
    rid="BRK-008",
    title_ar="شكشوكة خفيفة بزيت موزون",
    en_name="Light Shakshuka",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Budget`",
    difficulty="متوسط",
    cost="اقتصادي",
    active="8 د",
    total="23 د",
    equipment="مقلاة بغطاء · ميزان",
    ings=[
        ("OL001", 7),
        ("VG004", 60),
        ("VG003", 80),
        ("VG020", 200),
        ("EG001", 110),
        ("VG015", 6),
        ("SP004", 1),
        ("SP003", 1),
        ("SP001", 1),
        ("VG022", 10),
    ],
    instructions="1. حمّس البصل والفلفل بالزيت.\n2. أضف الثوم والصلصة والبهارات 8 د.\n3. اكسر البيض واغطِّ حتى ينضج.\n4. زيّن بقدونس.",
    storage="ثلاجة يوم واحد.",
    reheat="مقلاة هادئة.",
    prep="قطّع الخضار مسبقًا.",
    tips="ارفع البروتين بـ EG002 60 غ إضافي فوق الوجه.",
    subs="قدّم مع RI010 30 غ إن سمحت سعرات اليوم.",
)

add(
    "breakfast",
    "r-009-yogurt-honey-almond.md",
    350,
    rid="BRK-009",
    title_ar="زبادي يوناني بعسل موزون ولوز",
    en_name="Greek Yogurt Honey Almond",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Dairy` · `Quick`",
    difficulty="سهل",
    cost="متوسط",
    active="3 د",
    total="3 د",
    equipment="وعاء · ميزان",
    ings=[("DY001", 200), ("SA005", 12), ("NT001", 12), ("SP005", 1)],
    instructions="1. وزّن الكل.\n2. اخلط.\n3. قدّم فورًا.",
    storage="ثلاجة ساعات قليلة؛ أضف اللوز عند الأكل.",
    reheat="لا.",
    prep="يمكن وزن العسل واللوز مسبقًا.",
    tips="العسل بالجرام لا بالملعقة الحرة.",
    subs="SA005 → FR006 15 غ مفروم.",
)

add(
    "breakfast",
    "r-010-turkey-egg-muffins.md",
    340,
    rid="BRK-010",
    title_ar="مافن بيض بالفرن مع ديك رومي",
    en_name="Turkey Egg Muffins",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Oven` · `Contains Eggs` · `Meal Prep` · `Freezer Friendly`",
    difficulty="متوسط",
    cost="متوسط",
    active="10 د",
    total="28 د",
    equipment="قالب مافن · فرن · ميزان",
    ings=[
        ("EG001", 220),
        ("EG002", 120),
        ("TK003", 120),
        ("VG008", 80),
        ("VG003", 60),
        ("OL001", 4),
    ],
    servings=3,
    instructions="1. حرّارة 180°م.\n2. اخلط الكل (دفعة 6 مافن).\n3. قسّم على 6.\n4. اخبز 15–18 د.\n5. الحصة = مافنين (ثلث الدفعة).",
    storage="ثلاجة 3 أيام · تجميد جيد.",
    reheat="مايكرو دقيقة.",
    prep="مثالي لأسبوع.",
    tips="دهّن القالب بالـ4 غ فقط.",
    subs="TK003 → CH002 بنفس الوزن.",
)

add(
    "breakfast",
    "r-011-chicken-egg-wrap.md",
    430,
    rid="BRK-011",
    title_ar="لفة إفطار دجاج وبيض",
    en_name="Chicken Egg Breakfast Wrap",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Quick`",
    difficulty="سهل",
    cost="متوسط",
    active="8 د",
    total="13 د",
    equipment="مقلاة · ميزان",
    ings=[
        ("RI009", 50),
        ("EG002", 90),
        ("EG001", 55),
        ("CH002", 70),
        ("DY001", 30),
        ("VG007", 40),
        ("OL001", 3),
    ],
    instructions="1. سخّن التورتيلا.\n2. اطبخ البيض بالزيت.\n3. وزّع الدجاج والزبادي والخس.\n4. لفّ.",
    storage="يُلفّ عند الأكل.",
    reheat="الدجاج فقط إن باردًا.",
    prep="دجاج من تجهيز الأحد.",
    tips="لا تستخدم تورتيلا كبيرة بلا وزن.",
    subs="RI009 → تحقق وزن 50 غ من الملصق.",
)

add(
    "breakfast",
    "r-012-warm-oats-milk-yogurt.md",
    400,
    rid="BRK-012",
    title_ar="شوفان ساخن بحليب وزبادي",
    en_name="Warm Oats Milk Yogurt",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Dairy` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="12 د",
    equipment="قدر صغير · ميزان",
    ings=[("RI005", 45), ("DY004", 200), ("DY001", 100), ("SP005", 1), ("FR001", 80)],
    instructions="1. اطبخ الشوفان بالحليب.\n2. ارفع عن النار.\n3. قلّب الزبادي.\n4. أضف التفاح.",
    storage="ثلاجة يوم — أعد تدفئة بلا غلي الزبادي.",
    reheat="حمام أو مايكرو خفيف ثم أضف زبادي طازج إن لزم.",
    prep="قطّع التفاح مساءً بقليل ليمون.",
    tips="خطأ شائع: غلي الزبادي فيفسد القوام.",
    subs="FR001 → FR004 بنفس الوزن.",
)

add(
    "breakfast",
    "r-013-boiled-eggs-apple-yogurt.md",
    350,
    rid="BRK-013",
    title_ar="بيض مسلوق وتفاح وزبادي",
    en_name="Boiled Eggs Apple Yogurt",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Quick` · `Contains Eggs` · `Contains Dairy`",
    difficulty="سهل",
    cost="اقتصادي",
    active="3 د",
    total="3 د (بعد سلق مسبق)",
    equipment="وعاء · ميزان",
    ings=[("EG003", 110), ("DY001", 150), ("FR001", 150), ("SP001", 1)],
    instructions="1. سلق مسبق مساءً.\n2. صباحًا وزّن وقدّم.",
    storage="بيض مسلوق ثلاجة 3 أيام.",
    reheat="لا يلزم.",
    prep="ممتاز.",
    tips="ملح خفيف فقط.",
    subs="DY001 → DY011.",
)

add(
    "breakfast",
    "r-014-veggie-egg-skillet.md",
    360,
    rid="BRK-014",
    title_ar="مقلاة خضار وبيض للأيام الأهدأ",
    en_name="Veggie Egg Skillet",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Budget`",
    difficulty="متوسط",
    cost="اقتصادي",
    active="8 د",
    total="18 د",
    equipment="مقلاة بغطاء · ميزان",
    ings=[
        ("OL001", 5),
        ("VG002", 100),
        ("VG009", 80),
        ("VG004", 40),
        ("EG001", 110),
        ("EG002", 60),
        ("SP003", 1),
        ("SP001", 1),
    ],
    instructions="1. اقلي الخضار بالزيت.\n2. صب البيض.\n3. غطِّ حتى ينضج.",
    storage="ثلاجة يوم.",
    reheat="مقلاة.",
    prep="قطّع الخضار مسبقًا.",
    tips="لا تزد الزيت.",
    subs="VG002 → VG003.",
)

add(
    "breakfast",
    "r-015-protein-french-toast.md",
    440,
    rid="BRK-015",
    title_ar="فرنش توست بروتين",
    en_name="Protein French Toast",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Contains Dairy`",
    difficulty="متوسط",
    cost="متوسط",
    active="8 د",
    total="15 د",
    equipment="مقلاة · وعاء · ميزان",
    ings=[
        ("RI010", 60),
        ("EG001", 55),
        ("EG002", 90),
        ("DY004", 40),
        ("SP005", 1),
        ("OL001", 4),
        ("DY001", 80),
    ],
    instructions="1. اخفق البيض والبياض والحليب والقرفة.\n2. اغمس الخبز.\n3. اقلي بالزيت الموزون.\n4. قدّم مع زبادي.",
    storage="يُفضل فورًا.",
    reheat="محمصة سريعة.",
    prep="اخفق الخليط مسبقًا.",
    tips="لا تغمر الزيت.",
    subs="DY001 للتقديم → DY011.",
)

add(
    "breakfast",
    "r-016-avocado-egg-toast.md",
    420,
    rid="BRK-016",
    title_ar="توست أفوكادو وبيض مسلوق بوزن صارم",
    en_name="Avocado Egg Toast",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Eggs` · `Quick`",
    difficulty="سهل",
    cost="متوسط",
    active="5 د",
    total="5 د",
    equipment="شوكة · ميزان",
    ings=[("RI010", 45), ("FR011", 50), ("EG003", 110), ("FR005", 5), ("SP008", 1), ("SP001", 1)],
    instructions="1. هرِس الأفوكادو مع الليمون والملح.\n2. وزّع على التوست.\n3. قطّع البيض المسلوق فوقه.",
    storage="لا يُخزَّن مهروسًا طويلًا.",
    reheat="لا.",
    prep="سلق البيض مسبقًا.",
    tips="لا تتجاوز 50 غ أفوكادو.",
    subs="FR011 → DY003 80 غ إن أردت دهونًا أقل.",
)

add(
    "breakfast",
    "r-017-egg-bean-burrito.md",
    480,
    rid="BRK-017",
    title_ar="إفطار بوريتو بيض وفاصوليا",
    en_name="Egg Bean Breakfast Burrito",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `High Fiber`",
    difficulty="متوسط",
    cost="اقتصادي",
    active="10 د",
    total="18 د",
    equipment="مقلاة · ميزان",
    ings=[
        ("RI009", 55),
        ("EG001", 55),
        ("EG002", 45),
        ("LG004", 80),
        ("DY012", 20),
        ("VG020", 40),
        ("OL001", 4),
    ],
    instructions="1. اطبخ البيض بالزيت.\n2. أدفئ الفاصوليا والصلصة.\n3. لفّ في التورتيلا مع الجبن.",
    storage="ثلاجة يوم ملفوفًا جافًا.",
    reheat="مقلاة أو مايكرو بغطاء.",
    prep="فاصوليا مصفاة جاهزة.",
    tips="صفِّ الفاصوليا جيدًا.",
    subs="LG004 → LG005.",
)

add(
    "breakfast",
    "r-018-chia-yogurt-pudding.md",
    330,
    rid="BRK-018",
    title_ar="بودينغ چيا وزبادي",
    en_name="Chia Yogurt Pudding",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Dairy` · `Meal Prep` · `High Fiber`",
    difficulty="سهل",
    cost="متوسط",
    active="5 د",
    total="5 د + تبريد ليلي",
    equipment="علبة · ميزان",
    ings=[("SD001", 20), ("DY001", 180), ("DY004", 60), ("SA007", 1), ("FR003", 80)],
    instructions="1. اخلط الشيا والزبادي والحليب والفانيليا.\n2. برد ليلة.\n3. زيّن فراولة.",
    storage="ثلاجة يومين.",
    reheat="لا.",
    prep="ممتاز ليليًا.",
    tips="حرّك بعد 10 دقائق أول ليلة لمنع التكتل.",
    subs="FR003 → FR004.",
)

add(
    "breakfast",
    "r-019-smoothie-bowl.md",
    400,
    rid="BRK-019",
    title_ar="وعاء سموذي بالمعلقة (سموثي باول)",
    en_name="Smoothie Bowl",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Blender` · `Contains Dairy` · `Quick`",
    difficulty="سهل",
    cost="متوسط",
    active="5 د",
    total="5 د",
    equipment="خلاط · ميزان · ملعقة",
    ings=[("DY001", 200), ("FR002", 100), ("FR004", 80), ("DY004", 50), ("SD003", 8)],
    instructions="1. اخفق كثيفًا.\n2. صب في وعاء.\n3. كل بالمعلقة لا بالشفاط.",
    storage="فورًا.",
    reheat="لا.",
    prep="جمّد الموز مقطعًا.",
    tips="القوام الكثيف يزيد الشبع.",
    subs="SD003 → SD001 بنفس الوزن.",
)

add(
    "breakfast",
    "r-020-spinach-feta-egg-cups.md",
    310,
    rid="BRK-020",
    title_ar="أكواب بيض سبانخ وفيتا خفيفة",
    en_name="Spinach Feta Egg Cups",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Oven` · `Contains Eggs` · `Contains Dairy` · `Meal Prep`",
    difficulty="متوسط",
    cost="متوسط",
    active="10 د",
    total="25 د",
    equipment="قالب أكواب · فرن · ميزان",
    ings=[("EG001", 160), ("EG002", 80), ("VG008", 100), ("DY006", 30), ("OL001", 3)],
    servings=2,
    instructions="1. دفعة 4 أكواب؛ الحصة = كوبين.\n2. اخلط الكل.\n3. اخبز 180°م ≈ 15 د.",
    storage="ثلاجة 3 أيام.",
    reheat="مايكرو 45–60 ث.",
    prep="ممتاز.",
    tips="دهّن القالب بـ3 غ فقط.",
    subs="DY006 → DY003 40 غ (أعد الحساب).",
)

add(
    "breakfast",
    "r-021-oats-peanut-butter.md",
    460,
    rid="BRK-021",
    title_ar="شوفان بزبدة فول سوداني موزونة",
    en_name="Oats Peanut Butter",
    cat_ar="إفطار",
    tags="`Breakfast` · `Moderate Protein` · `Stovetop` · `Contains Dairy` · `Calorie Dense`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="12 د",
    equipment="قدر · ميزان",
    ings=[("RI005", 50), ("DY004", 180), ("NT002", 15), ("DY001", 80), ("SP005", 1)],
    instructions="1. اطبخ الشوفان بالحليب.\n2. أزل عن النار.\n3. قلّب زبدة الفول والزبادي البارد.",
    storage="ثلاجة يوم.",
    reheat="خفيف؛ أضف الزبادي بعد التسخين.",
    prep="نعم.",
    tips="بروتين أقل نسبيًا — أكمل لاحقًا بسناك.",
    subs="NT002 → NT001 15 غ.",
)

add(
    "breakfast",
    "r-022-turkey-potato-hash.md",
    470,
    rid="BRK-022",
    title_ar="هاش بطاطس وديك رومي إفطار",
    en_name="Turkey Potato Hash",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs`",
    difficulty="متوسط",
    cost="متوسط",
    active="10 د",
    total="25 د",
    equipment="مقلاة · ميزان",
    ings=[
        ("PO001", 150),
        ("TK003", 100),
        ("VG004", 50),
        ("OL001", 7),
        ("EG001", 55),
        ("SP003", 1),
        ("SP001", 1),
    ],
    instructions="1. اقلي البطاطس حتى تنضج.\n2. أضف البصل والرومي.\n3. قدّم مع بيضة.",
    storage="ثلاجة يومين بلا البيض.",
    reheat="مقلاة ثم بيض طازج.",
    prep="اسلقي/قطّعي البطاطس مسبقًا.",
    tips="لا تغمر الزيت.",
    subs="TK003 → CH002.",
)

add(
    "breakfast",
    "r-023-warm-tuna-tomato-toast.md",
    370,
    rid="BRK-023",
    title_ar="تونة ساخنة على توست مع طماطم",
    en_name="Warm Tuna Tomato Toast",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Quick` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="10 د",
    equipment="مقلاة صغيرة · ميزان",
    ings=[("FH003", 120), ("RI010", 40), ("VG005", 90), ("DY001", 30), ("SP003", 1), ("OL001", 2)],
    instructions="1. ادمج التونة والزبادي والبهارات.\n2. أدفئ خفيفًا.\n3. وزّع على توست مرشوش بزيت 2 غ · طماطم فوق.",
    storage="التونة المخلوطة ≤ يوم.",
    reheat="خفيف فقط.",
    prep="نعم.",
    tips="صفِّ التونة جيدًا.",
    subs="OL001 اختياري — احذفه لخفض دهون.",
)

add(
    "breakfast",
    "r-024-protein-porridge.md",
    390,
    rid="BRK-024",
    title_ar="عصيدة شوفان عالية البروتين بحليب ومسحوق",
    en_name="Protein Porridge with Whey",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Dairy`",
    difficulty="سهل",
    cost="متوسط",
    active="5 د",
    total="12 د",
    equipment="قدر · ميزان",
    ings=[("RI005", 40), ("DY004", 200), ("WH001", 25), ("SP005", 1)],
    instructions="1. اطبخ الشوفان بالحليب.\n2. ارفع عن الغليان.\n3. قلّب مسحوق البروتين خارج الغليان.",
    storage="ثلاجة يوم — أعد تقليب.",
    reheat="خفيف جدًا مع رشة حليب.",
    prep="وزّن المسحوق مسبقًا.",
    tips="تحقق ملصق مسحوقك؛ WH001 قيمة صنفية.",
    subs="إن لم يتوفر المسحوق: DY001 180 غ بعد الطبخ (أعد تسمية الوجبة).",
)

add(
    "breakfast",
    "r-025-labneh-cucumber-zaatar.md",
    300,
    rid="BRK-025",
    title_ar="لبنة خفيفة مع خيار وزعتر",
    en_name="Labneh Cucumber Zaatar",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Contains Dairy` · `Quick`",
    difficulty="سهل",
    cost="متوسط",
    active="5 د",
    total="5 د",
    equipment="طبق · ميزان",
    ings=[("DY010", 150), ("VG006", 100), ("OL001", 5), ("SP009", 2), ("VG005", 80)],
    instructions="1. وزّن اللبنة.\n2. رُش الزيت والزعتر.\n3. قدّم مع خيار وطماطم.",
    storage="ثلاجة يوم.",
    reheat="لا.",
    prep="نعم.",
    tips="ادعم بـ EG003 إن احتجت بروتينًا.",
    subs="DY010 → DY001 180 غ مصفّى منزليًا.",
)

add(
    "breakfast",
    "r-026-leftover-chicken-rice-bowl.md",
    450,
    rid="BRK-026",
    title_ar="وعاء بقايا دجاج وإفطار أرز صغير",
    en_name="Leftover Chicken Rice Breakfast Bowl",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Leftover Friendly` · `Quick`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="8 د",
    equipment="مقلاة أو مايكرو · ميزان",
    ings=[("CH002", 150), ("RI001", 100), ("VG006", 80), ("DY001", 40), ("SP003", 1)],
    instructions="1. أعد تسخين الدجاج والأرز.\n2. قدّم مع خيار وصوص زبادي.",
    storage="بقايا دجاج ≤ 3 أيام.",
    reheat="مايكرو أو مقلاة بلا زيت إضافي.",
    prep="يعتمد على بقايا مسبقة.",
    tips="وزّن الأرز المطبوخ دائمًا.",
    subs="RI001 → PO002 150 غ.",
)

add(
    "breakfast",
    "r-027-cinnamon-apple-yogurt.md",
    320,
    rid="BRK-027",
    title_ar="تفاح مطبوخ بالقرفة مع زبادي",
    en_name="Cinnamon Apple Yogurt",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Dairy` · `Budget`",
    difficulty="سهل",
    cost="اقتصادي",
    active="5 د",
    total="15 د",
    equipment="قدر صغير · ميزان",
    ings=[("FR001", 180), ("WT001", 30), ("SP005", 2), ("DY001", 200), ("NT001", 10)],
    instructions="1. اطبخ التفاح بالماء والقرفة حتى يلين.\n2. برد قليلًا.\n3. قدّم فوق الزبادي مع لوز.",
    storage="التفاح المطبوخ ثلاجة 3 أيام.",
    reheat="التفاح فقط.",
    prep="نعم.",
    tips="لا تضف سكرًا.",
    subs="NT001 → احذف لخفض سعرات.",
)

add(
    "breakfast",
    "r-028-light-egg-in-a-nest.md",
    390,
    rid="BRK-028",
    title_ar="بيض في العش (خبز مفرغ) بإصدار خفيف",
    en_name="Light Egg in a Nest",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Oven` · `Contains Eggs` · `Contains Dairy`",
    difficulty="متوسط",
    cost="اقتصادي",
    active="8 د",
    total="20 د",
    equipment="فرن · ميزان",
    ings=[
        ("RI010", 55),
        ("EG001", 55),
        ("EG002", 45),
        ("OL001", 3),
        ("DY012", 15),
        ("VG008", 30),
    ],
    instructions="1. افرغ وسط الخبز برفق.\n2. ضع السبانخ والجبن.\n3. صب البيض والبياض.\n4. فرن 180°م حتى ينضج.",
    storage="فورًا.",
    reheat="فرن خفيف.",
    prep="محدود.",
    tips="لا تكسر إطار الخبز.",
    subs="DY012 → DY003 25 غ.",
)

add(
    "breakfast",
    "r-029-oat-crepe-cottage.md",
    410,
    rid="BRK-029",
    title_ar="كريب شوفان رفيع بحشوة قريش",
    en_name="Oat Crepe with Cottage",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `Stovetop` · `Contains Eggs` · `Contains Dairy`",
    difficulty="متوسط",
    cost="اقتصادي",
    active="10 د",
    total="20 د",
    equipment="مقلاة رفيعة · ميزان · مطحنة",
    ings=[
        ("RI005", 45),
        ("EG001", 55),
        ("EG002", 60),
        ("DY004", 60),
        ("OL001", 4),
        ("DY003", 120),
        ("VG006", 50),
    ],
    instructions="1. اطحن الشوفان واخلط مع البيض والبياض والحليب.\n2. اصنع كريبين رفيعين بالزيت.\n3. احشِ بالقريش والخيار.",
    storage="الكريب مطبوخًا ثلاجة يوم.",
    reheat="مقلاة جافة ثم الحشوة باردة.",
    prep="اخلط العجينة مسبقًا.",
    tips="العجينة رفيعة تمنع الجفاف.",
    subs="DY003 → DY001.",
)

add(
    "breakfast",
    "r-030-emergency-yogurt-tuna.md",
    340,
    rid="BRK-030",
    title_ar="إفطار طوارئ: زبادي وتونة في دقيقتين",
    en_name="Emergency Yogurt Tuna",
    cat_ar="إفطار",
    tags=f"{T_BRK} · `No Cook` · `Quick` · `Emergency Meal` · `Office Friendly`",
    difficulty="سهل",
    cost="اقتصادي",
    active="2 د",
    total="2 د",
    equipment="وعاء · ميزان",
    ings=[("DY001", 150), ("FH003", 100), ("FR005", 5), ("SP002", 1), ("VG006", 60)],
    instructions="1. اخلط في وعاء واحد.\n2. كل فورًا.",
    storage="لا — طوارئ فقط.",
    reheat="لا.",
    prep="علب تونة في الدرج.",
    tips="صفِّ التونة.",
    subs="VG006 اختياري.",
)

# ===================== LUNCH =====================
T_LUN = "`Lunch` · `High Protein` · `Halal`"

add("lunch","r-001-grilled-chicken-basmati.md",520,
    rid="LUN-001",title_ar="صدر دجاج مشوي مع أرز بسمتي وخيار",en_name="Grilled Chicken Basmati Cucumber",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Office Friendly` · `Moderate Cost` · `Oven`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="صينية فرن · ميزان · علبة مقسّمة",
    ings=[("CH001",200),("RI001",150),("VG006",120),("OL001",7),("VG015",6),("SP003",2),("SP006",2),("FR005",10),("SP001",1),("SP002",1),("DY001",40)],
    instructions="1. سخّن الفرن إلى 200°م.\n2. وزّن الدجاج · ادهنه بالزيت والثوم والبهارات والليمون.\n3. اشوِ 20–25 د حتى ينضج.\n4. وزّن الأرز والخيار؛ الصوص منفصل.\n5. قطّع الدجاج قبل الإغلاق.",
    storage="ثلاجة 3–4 أيام. جمّد الدجاج والأرز بلا خيار.",reheat="مايكرو 90–120 ث · الصوص بعد التسخين.",
    prep="اطبخ دفعة 3–4 صدور مرة واحدة.",tips="بابريكا مدخنة بدل زيادة الزيت.",
    subs="CH001 → TK001 · RI001 → PO002 180 غ · DY001 → DY011.")

add("lunch","r-002-turkey-mince-potato.md",480,
    rid="LUN-002",title_ar="لحم ديك رومي مفروم مع بطاطس مشوية",en_name="Turkey Mince Roast Potato",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Budget` · `Oven`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="40 د",equipment="صينية · مقلاة · ميزان",
    ings=[("TK002",180),("PO001",200),("VG004",60),("VG005",80),("VG003",70),("OL001",8),("SP003",2),("SP004",2),("VG015",5),("SP001",1),("SP002",1)],
    instructions="1. قطّع البطاطس · ادهن بزيت جزئي واشوِ.\n2. اقلي المفروم والبصل والثوم والخضار.\n3. اجمع مع البطاطس.",
    storage="ثلاجة 3 أيام.",reheat="فرن أو مايكرو.",prep="ممتاز.",tips="وزّن البطاطس نيئة قبل الشوي.",
    subs="TK002 → CH004.")

add("lunch","r-003-tuna-chickpea-bowl.md",430,
    rid="LUN-003",title_ar="وعاء تونة وحمص وخضار مكتبي",en_name="Tuna Chickpea Desk Bowl",
    cat_ar="غداء",tags=f"{T_LUN} · `No Cook` · `Quick` · `Cold Meal` · `Office Friendly`",
    difficulty="سهل",cost="اقتصادي",active="8 د",total="8 د",equipment="وعاء · ميزان",
    ings=[("FH003",140),("LG001",100),("VG006",100),("VG021",80),("DY001",50),("FR005",10),("OL001",5),("VG022",8),("SP001",1),("SP002",1)],
    instructions="1. صفِّ التونة والحمص.\n2. اخلط مع الخضار والزبادي والليمون والزيت.\n3. زيّن بقدونس.",
    storage="ثلاجة يوم.",reheat="لا.",prep="نعم للمكتب.",tips="صفِّ جيدًا لتقليل الصوديوم.",
    subs="LG001 → LG005.")

add("lunch","r-004-chicken-quinoa-broccoli.md",550,
    rid="LUN-004",title_ar="دجاج وكينوا وبروكلي",en_name="Chicken Quinoa Broccoli",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="مقلاة · قدر · ميزان",
    ings=[("CH001",180),("RI003",140),("VG001",150),("OL001",7),("VG015",5),("FR005",8),("SP003",2),("SP001",1),("SP002",1)],
    instructions="1. اشوِ/اقلي الدجاج بالزيت والثوم.\n2. بخّر البروكلي.\n3. قدّم مع الكينوا والليمون.",
    storage="ثلاجة 3 أيام.",reheat="مايكرو.",prep="نعم.",tips="الكينوا مطبوخة وزنًا.",
    subs="RI003 → RI002.")

add("lunch","r-005-baked-salmon-sweet-potato.md",560,
    rid="LUN-005",title_ar="سلمون مخبوز مع بطاطا حلوة",en_name="Baked Salmon Sweet Potato",
    cat_ar="غداء",tags=f"{T_LUN} · `Oven` · `Moderate Cost`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="صينية فرن · ميزان",
    ings=[("FH002",150),("PO003",180),("VG007",40),("VG032",40),("VG006",60),("OL001",8),("FR005",10),("VG028",5),("SP001",1),("SP002",1)],
    instructions="1. اشوِ البطاطا والدهاز السلمون مع الزيت.\n2. حضّر السلطة.\n3. ليمون وشبت عند التقديم.",
    storage="ثلاجة يومين.",reheat="فرن خفيف.",prep="قطّع البطاطا مسبقًا.",tips="صفِّ excess زيت الصينية.",
    subs="FH002 → FH001 200 غ.")

add("lunch","r-006-light-chicken-shawarma-bowl.md",540,
    rid="LUN-006",title_ar="وعاء شاورما دجاج خفيفة",en_name="Light Chicken Shawarma Bowl",
    cat_ar="غداء",tags=f"{T_LUN} · `Stovetop` · `Meal Prep`",
    difficulty="سهل",cost="متوسط",active="12 د",total="30 د",equipment="مقلاة · ميزان",
    ings=[("CH001",190),("RI001",130),("VG007",60),("VG005",80),("VG006",80),("DY001",60),("VG015",5),("OL001",7),("SP004",2),("SP003",2),("SP006",2),("FR005",10),("SP001",1)],
    instructions="1. تبل الدجاج بالبهارات والزيت.\n2. اقلي حتى ينضج.\n3. قدّم مع الأرز والسلطة والزبادي بالثوم والليمون.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة.",prep="نعم.",tips="بهارات بلا سكر مضاف.",
    subs="RI001 → RI004.")

add("lunch","r-007-beef-strips-rice-veg.md",580,
    rid="LUN-007",title_ar="شرائح لحم مع أرز وخضار",en_name="Beef Strips Rice Veg",
    cat_ar="غداء",tags=f"{T_LUN} · `Stovetop` · `Quick`",
    difficulty="سهل",cost="متوسط",active="12 د",total="25 د",equipment="مقلاة واسعة · ميزان",
    ings=[("BF002",160),("RI001",140),("VG003",100),("VG004",50),("VG001",80),("OL001",8),("SA001",15),("VG015",5),("VG016",4),("SP002",1)],
    instructions="1. قلّب اللحم سريعًا.\n2. أضف الخضار والثوم والزنجبيل والصويا.\n3. قدّم مع الأرز.",
    storage="ثلاجة يومين.",reheat="مقلاة ساخنة.",prep="قطّع اللحم مسبقًا.",tips="لا تُبالغ في طبخ اللحم.",
    subs="BF002 → CH001.")

add("lunch","r-008-lentils-with-chicken.md",510,
    rid="LUN-008",title_ar="عدس مطبوخ مع قطع دجاج",en_name="Lentils with Chicken",
    cat_ar="غداء",tags=f"{T_LUN} · `High Fiber` · `Budget` · `Meal Prep` · `Stovetop`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="35 د",equipment="قدر · ميزان",
    ings=[("CH001",150),("LG002",180),("VG004",50),("VG010",60),("VG005",80),("OL001",7),("SP004",2),("VG015",5),("SP001",1),("SP002",1),("WT001",50)],
    instructions="1. اقلي البصل والدجاج.\n2. أضف الخضار والعدس والماء والكمون.\n3. هادئ حتى يندمج.",
    storage="ثلاجة 4 أيام · تجميد جيد.",reheat="قدر.",prep="ممتاز.",tips="عدس مطبوخ وزنًا.",
    subs="LG002 → LG005.")

add("lunch","r-009-cottage-chicken-desk-plate.md",400,
    rid="LUN-009",title_ar="طبق قريش ودجاج مكتبي",en_name="Cottage Chicken Desk Plate",
    cat_ar="غداء",tags=f"{T_LUN} · `No Cook` · `Quick` · `Cold Meal` · `Office Friendly`",
    difficulty="سهل",cost="متوسط",active="5 د",total="5 د",equipment="علبة · ميزان",
    ings=[("DY003",180),("CH002",120),("VG006",100),("VG005",80),("SP002",1),("SP007",1),("OL001",4)],
    instructions="1. وزّن الكل في العلبة.\n2. رشة زيت وتوابل.\n3. كل باردًا.",
    storage="ثلاجة يوم.",reheat="لا.",prep="نعم.",tips="الدجاج مسبق الطبخ.",
    subs="CH002 → FH003.")

add("lunch","r-010-wholewheat-pasta-chicken.md",560,
    rid="LUN-010",title_ar="مكرونة قمح كامل بدجاج",en_name="Wholewheat Pasta Chicken",
    cat_ar="غداء",tags=f"{T_LUN} · `Stovetop` · `Meal Prep`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="30 د",equipment="قدرين · ميزان",
    ings=[("RI006",70),("CH001",160),("VG020",120),("VG004",40),("VG015",5),("OL001",7),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. اسلق المكرونة حسب الوزن الجاف.\n2. اقلي الدجاج والبصل والثوم.\n3. أضف الصلصة واخلط مع المكرونة.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة برشة ماء.",prep="نعم.",tips="لا تزد الزيت.",
    subs="RI006 → RI007 180 غ مطبوخ (أعد الحساب).")

add("lunch","r-011-shrimp-rice-salad.md",470,
    rid="LUN-011",title_ar="جمبري مقلي سريع مع أرز وسلطة",en_name="Shrimp Rice Salad",
    cat_ar="غداء",tags=f"{T_LUN} · `Quick` · `Moderate Cost` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="10 د",total="18 د",equipment="مقلاة · ميزان",
    ings=[("SH001",180),("RI001",120),("VG007",70),("VG006",70),("VG005",60),("OL001",7),("VG015",4),("FR005",12),("SP003",2),("SP001",1),("SP002",1)],
    instructions="1. جفّف الجمبري · تبل.\n2. اقلي بالزيت والثوم 3–5 د.\n3. قدّم مع الأرز والسلطة والليمون.",
    storage="ثلاجة ≤ يوم.",reheat="خفيف أو بارد مع السلطة.",prep="أرز مسبق.",tips="لا تُبالغ في القلي.",
    subs="SH001 → FH001.")

add("lunch","r-012-egg-chicken-protein-box.md",450,
    rid="LUN-012",title_ar="علبة بيض مسلوق ودجاج مكتبية",en_name="Egg Chicken Protein Box",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Office Friendly` · `Quick` · `No Cook`",
    difficulty="سهل",cost="اقتصادي",active="8 د",total="20 د",equipment="قدر سلق · علبة · ميزان",
    ings=[("EG003",110),("CH002",120),("VG006",100),("VG010",80),("FR001",100),("SP001",1),("SA002",20)],
    instructions="1. اسلق البيض · برّد وقشّر.\n2. وزّن الدجاج والخضار والفاكهة.\n3. غمس منفصل.",
    storage="ثلاجة 3 أيام.",reheat="لا يلزم.",prep="ممتاز.",tips="غمس منفصل للحفاظ على القرمشة.",
    subs="SA002 → DY001 30 غ.")

add("lunch","r-013-chicken-burrito-bowl.md",570,
    rid="LUN-013",title_ar="وعاء بوريتو دجاج",en_name="Chicken Burrito Bowl",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="12 د",total="30 د",equipment="مقلاة · ميزان",
    ings=[("CH001",180),("RI001",120),("LG004",80),("VG019",60),("VG005",70),("VG007",40),("DY001",50),("OL001",6),("SP008",3),("SP004",2),("FR005",8)],
    instructions="1. اقلي الدجاج بالبهارات.\n2. رتّب الأرز والفاصوليا والذرة والخضار.\n3. زبادي وليمون فوق الوجه.",
    storage="ثلاجة 3 أيام.",reheat="مايكرو.",prep="نعم.",tips="فاصوليا وذرة مصفاتان.",
    subs="LG004 → LG009.")

add("lunch","r-014-open-face-turkey-sandwich.md",420,
    rid="LUN-014",title_ar="ساندويتش مفتوح: ديك رومي على خبز أسمر",en_name="Open Face Turkey Sandwich",
    cat_ar="غداء",tags=f"{T_LUN} · `Quick` · `Office Friendly` · `Cold Meal` · `No Cook`",
    difficulty="سهل",cost="متوسط",active="5 د",total="5 د",equipment="ميزان · سكين",
    ings=[("RI010",50),("TK003",120),("VG007",30),("VG005",60),("VG006",40),("DY001",40),("SA002",10),("SP002",1)],
    instructions="1. حمّص الخبز خفيفًا اختياري.\n2. وزّع الزبادي والخردل.\n3. صفّ الرومي والخضار.",
    storage="ركّب عند الأكل.",reheat="لا.",prep="وزّن شرائح الرومي مسبقًا.",tips="مفتوح يقلل الخبز.",
    subs="TK003 → CH002.")

add("lunch","r-015-chicken-veg-stir-fry.md",500,
    rid="LUN-015",title_ar="قلابة دجاج وخضار بزيت موزون",en_name="Chicken Veg Stir Fry",
    cat_ar="غداء",tags=f"{T_LUN} · `Quick` · `Meal Prep` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="10 د",total="20 د",equipment="مقلاة واسعة · ميزان",
    ings=[("CH001",190),("VG003",80),("VG002",80),("VG014",90),("RI001",120),("OL001",8),("VG015",5),("SA001",12),("SP008",1)],
    instructions="1. قلّب الدجاج ثم الخضار.\n2. أضف الصويا والثوم.\n3. قدّم مع الأرز.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة.",prep="نعم.",tips="نار عالية ووقت قصير.",
    subs="RI001 → احذف لخفض كارب.")

add("lunch","r-016-tuna-rice-corn-bowl.md",480,
    rid="LUN-016",title_ar="وعاء تونة وأرز وذرة",en_name="Tuna Rice Corn Bowl",
    cat_ar="غداء",tags=f"{T_LUN} · `Quick` · `Office Friendly` · `Budget` · `No Cook`",
    difficulty="سهل",cost="اقتصادي",active="5 د",total="5 د",equipment="وعاء · ميزان",
    ings=[("FH003",140),("RI001",150),("VG019",70),("VG006",80),("DY001",40),("FR005",8),("OL001",4),("SP001",1)],
    instructions="1. صفِّ التونة والذرة.\n2. اخلط مع الأرز والزبادي والليمون.\n3. خيار على الوجه.",
    storage="ثلاجة يوم.",reheat="لا أو أرز فقط.",prep="نعم.",tips="أرز مطبوخ بارد أو فاتر.",
    subs="VG019 → VG033.")

add("lunch","r-017-greek-chicken-salad.md",490,
    rid="LUN-017",title_ar="سلطة يونانية بدجاج مشوي",en_name="Greek Chicken Salad",
    cat_ar="غداء",tags=f"{T_LUN} · `Cold Meal` · `Meal Prep` · `Grill`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="شواية/فرن · ميزان",
    ings=[("CH001",180),("VG007",80),("VG006",100),("VG005",100),("VG030",20),("DY006",30),("OL001",8),("FR005",12),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. اشوِ الدجاج.\n2. حضّر السلطة بالزيتون والفيتا.\n3. قطّع الدجاج فوقها.",
    storage="ثلاجة يومين · الصوص منفصل.",reheat="الدجاج فقط.",prep="نعم.",tips="وزّن الفيتا والزيتون.",
    subs="DY006 → DY003 50 غ.")

add("lunch","r-018-chicken-bulgur-roast-veg.md",530,
    rid="LUN-018",title_ar="دجاج مع برغل وخضار مشوية",en_name="Chicken Bulgur Roast Veg",
    cat_ar="غداء",tags=f"{T_LUN} · `Oven` · `Meal Prep` · `High Fiber`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="40 د",equipment="صينية · قدر · ميزان",
    ings=[("CH001",180),("RI004",150),("VG002",100),("VG003",80),("VG004",50),("OL001",8),("SP003",2),("SP007",2),("FR005",8)],
    instructions="1. اشوِ الدجاج والخضار.\n2. حضّر البرغل المطبوخ وزنًا.\n3. اجمع مع ليمون.",
    storage="ثلاجة 3 أيام.",reheat="مايكرو.",prep="نعم.",tips="برغل مطبوخ لا جاف.",
    subs="RI004 → RI003.")

add("lunch","r-019-light-turkey-chili-rice.md",520,
    rid="LUN-019",title_ar="تشيلي رومي خفيف مع أرز",en_name="Light Turkey Chili Rice",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Freezer Friendly` · `Batch Cook` · `Stovetop`",
    difficulty="متوسط",cost="اقتصادي",active="12 د",total="47 د",equipment="قدر كبير · ميزان",
    ings=[("TK002",300),("LG009",240),("VG005",300),("VG004",100),("VG003",100),("OL001",10),("VG015",10),("SP008",4),("SP004",4),("SP001",2),("RI001",200)],
    servings=2,
    instructions="1. اقلي البصل والفلفل · أضف المفروم.\n2. أضف الثوم والبهارات والطماطم والفاصوليا · 25 د.\n3. قسّم لحصتين · كل حصة مع 100 غ أرز (الدفعة تتضمن 200 غ أرز).",
    storage="ثلاجة 4 أيام · تجميد التشيلي بلا أرز.",reheat="قدر · الأرز منفصل.",prep="ممتاز.",tips="القيم لحصة واحدة من حصتين.",
    subs="TK002 → CH004 · RI001 → PO002 150 غ للحصة.")

add("lunch","r-020-skinless-thigh-root-veg.md",540,
    rid="LUN-020",title_ar="فخذ بلا جلد مع جذور مشوية",en_name="Skinless Thigh Root Veg",
    cat_ar="غداء",tags=f"{T_LUN} · `Oven` · `Comfort Meal`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="45 د",equipment="صينية فرن · ميزان",
    ings=[("CH003",200),("PO001",150),("VG010",100),("VG004",50),("OL001",8),("SP007",2),("VG015",5),("SP001",1),("SP002",1)],
    instructions="1. ادهن الفخذ والخضار بالزيت والأعشاب.\n2. اشوِ حتى ينضج اللحم.\n3. قدّم.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="قطّع الجذور مسبقًا.",tips="دهون أعلى قليلًا من الصدر — محسوبة.",
    subs="PO001 → PO003.")

add("lunch","r-021-white-fish-light-mash.md",470,
    rid="LUN-021",title_ar="سمك أبيض مخبوز مع بطاطس مهروسة خفيفة",en_name="White Fish Light Mash",
    cat_ar="غداء",tags=f"{T_LUN} · `Oven` · `Moderate Cost`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="صينية · قدر · ميزان",
    ings=[("FH001",200),("PO001",200),("DY004",40),("OL001",6),("VG015",4),("FR005",10),("VG022",5),("SP001",1),("SP002",1),("VG011",80)],
    instructions="1. اسلق البطاطس واهرِسها بالحليب بلا زبدة.\n2. اخبز السمك بالزيت والثوم.\n3. قدّم مع فاصوليا خضراء.",
    storage="ثلاجة يومين.",reheat="فرن خفيف.",prep="نعم.",tips="لا تضف زبدة للهرس.",
    subs="VG011 → VG033.")

add("lunch","r-022-chicken-zucchini-light-pesto.md",450,
    rid="LUN-022",title_ar="دجاج وكبوتشيني بيستو خفيف",en_name="Chicken Zucchini Light Pesto",
    cat_ar="غداء",tags=f"{T_LUN} · `Lower Carb Option` · `Stovetop`",
    difficulty="متوسط",cost="متوسط",active="12 د",total="25 د",equipment="مقلاة · محضرة طعام · ميزان",
    ings=[("CH001",190),("VG002",250),("VG031",20),("VG015",4),("OL001",10),("DY007",10),("NT001",8),("SP001",1),("SP002",1),("FR005",5)],
    instructions="1. اطحن البيستو الخفيف (ريحان ثوم زيت لوز بارميزان).\n2. اقلي الدجاج.\n3. قلّب شرائط الكوسة مع البيستو.",
    storage="ثلاجة يومين.",reheat="خفيف.",prep="البيستو مسبقًا.",tips="وزّن الزيت في البيستو.",
    subs="NT001 → SD002 8 غ.")

add("lunch","r-023-white-bean-chicken-stew.md",500,
    rid="LUN-023",title_ar="يخنة فاصوليا بيضاء بدجاج",en_name="White Bean Chicken Stew",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Freezer Friendly` · `High Fiber` · `Stovetop`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="40 د",equipment="قدر · ميزان",
    ings=[("CH001",160),("LG005",160),("VG005",100),("VG004",50),("VG010",60),("VG026",40),("OL001",7),("VG015",5),("WT001",120),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. اقلي البصل والدجاج.\n2. أضف الخضار والفاصوليا والماء.\n3. هادئ حتى يتماسك.",
    storage="ثلاجة 4 أيام · تجميد.",reheat="قدر.",prep="ممتاز.",tips="يمكن خبز 30 غ إن احتجت.",
    subs="VG026 → VG003.")

add("lunch","r-024-leftover-roast-chicken-slaw.md",460,
    rid="LUN-024",title_ar="دجاج مشوي متبقي مع كولسلو خفيف",en_name="Leftover Roast Chicken Slaw",
    cat_ar="غداء",tags=f"{T_LUN} · `Leftover Friendly` · `Quick` · `Office Friendly` · `No Cook`",
    difficulty="سهل",cost="اقتصادي",active="8 د",total="8 د",equipment="وعاء · ميزان",
    ings=[("CH002",150),("VG012",120),("VG010",60),("DY001",60),("SA008",10),("RI001",100),("SP001",1),("SP002",1),("SA002",8)],
    instructions="1. برش الملفوف والجزر.\n2. اخلط مع الزبادي والخل والخردل.\n3. أضف الدجاج والأرز.",
    storage="ثلاجة يوم.",reheat="لا.",prep="نعم.",tips="يمكن RI010 40 غ بدل الأرز.",
    subs="RI001 → RI010 40 غ.")

add("lunch","r-025-triple-protein-box.md",440,
    rid="LUN-025",title_ar="بوكس بروتين: بيض ودجاج وقريش",en_name="Triple Protein Box",
    cat_ar="غداء",tags=f"{T_LUN} · `Office Friendly` · `Quick` · `Meal Prep` · `No Cook`",
    difficulty="سهل",cost="متوسط",active="8 د",total="8 د",equipment="علبة · ميزان",
    ings=[("EG003",55),("EG002",60),("CH002",100),("DY003",120),("VG006",80),("VG005",70),("RI001",80),("SP002",1),("SP007",1)],
    instructions="1. وزّن البروتينات الثلاثة.\n2. أضف الخضار والأرز.\n3. توابل خفيفة.",
    storage="ثلاجة يومين.",reheat="اختياري للأرز فقط.",prep="ممتاز.",tips="البياض المسلوق منفصل أو إضافي.",
    subs="CH002 → FH003.")

add("lunch","r-026-chicken-mince-cauli-rice-mix.md",430,
    rid="LUN-026",title_ar="دجاج مفروم مع أرز قرنبيط مخلوط",en_name="Chicken Mince Cauli Rice Mix",
    cat_ar="غداء",tags=f"{T_LUN} · `Lower Carb Option` · `Meal Prep` · `Stovetop`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="25 د",equipment="مقلاة · ميزان",
    ings=[("CH004",180),("RI001",70),("VG014",150),("VG004",50),("VG005",80),("OL001",7),("SP003",2),("SP004",2),("VG015",5),("VG022",8)],
    instructions="1. اقلي المفروم والبصل والثوم.\n2. أضف الطماطم والبهارات.\n3. أرز قرنبيط ثم الأرز المطبوخ للخلط.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة.",prep="نعم.",tips="القرنبيط ليس بديل بروتين.",
    subs="زد RI001 إلى 100 غ إن احتجت كاربًا.")

add("lunch","r-027-cold-tuna-pasta-salad.md",520,
    rid="LUN-027",title_ar="سلطة مكرونة باردة بالتونة",en_name="Cold Tuna Pasta Salad",
    cat_ar="غداء",tags=f"{T_LUN} · `Office Friendly` · `Meal Prep` · `Cold Meal`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="25 د",equipment="قدر · وعاء · ميزان",
    ings=[("RI006",65),("FH003",130),("VG006",80),("VG005",70),("VG019",50),("DY001",50),("FR005",8),("OL001",5),("VG028",5),("SP001",1),("SP002",1)],
    instructions="1. اسلق المكرونة وزّن جافًا.\n2. برّد واخلط التونة والخضار والزبادي.\n3. زيّن شبت.",
    storage="ثلاجة يومين.",reheat="لا.",prep="ممتاز بلا مايكرو.",tips="صفِّ التونة.",
    subs="FH003 → CH002.")

add("lunch","r-028-chicken-light-mash-green-beans.md",500,
    rid="LUN-028",title_ar="دجاج مع بطاطس مهروسة خفيفة وفاصوليا خضراء",en_name="Chicken Light Mash Green Beans",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Comfort Meal` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="قدر · مقلاة · ميزان",
    ings=[("CH001",190),("PO001",200),("DY004",35),("VG011",120),("OL001",7),("VG015",4),("SP003",2),("SP001",1),("SP002",1)],
    instructions="1. اطبخ الدجاج.\n2. اسلق واهرِس البطاطس بالحليب.\n3. بخّر الفاصوليا.",
    storage="ثلاجة 3 أيام.",reheat="مايكرو.",prep="نعم.",tips="بدون زبدة.",
    subs="PO001 → 160 غ لخفض سعرات.")

add("lunch","r-029-chicken-halloumi-salad.md",530,
    rid="LUN-029",title_ar="سلطة دجاج وحلوم",en_name="Chicken Halloumi Salad",
    cat_ar="غداء",tags=f"{T_LUN} · `Grill` · `Moderate Cost`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="مقلاة شواء · ميزان",
    ings=[("CH001",150),("DY008",40),("VG007",80),("VG006",70),("VG005",70),("OL001",6),("FR005",10),("SP009",2),("SP001",1)],
    instructions="1. اشوِ الدجاج والحلوم موزونًا.\n2. رتّب السلطة.\n3. ليمون وزعتر.",
    storage="ثلاجة يوم.",reheat="الحلوم طازج أفضل.",prep="الدجاج مسبق.",tips="الحلوم سريع الاشتعال — راقب الوزن.",
    subs="أضف PO002 120 غ يوم كارب.")

add("lunch","r-030-light-chicken-chickpea-curry.md",560,
    rid="LUN-030",title_ar="كاري دجاج خفيف مع حمص وأرز",en_name="Light Chicken Chickpea Curry",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Stovetop` · `High Fiber`",
    difficulty="متوسط",cost="اقتصادي",active="12 د",total="35 د",equipment="قدر · ميزان",
    ings=[("CH001",170),("LG001",100),("VG005",150),("VG004",60),("DY001",50),("OL001",8),("SP004",3),("SP010",3),("SP008",2),("VG015",5),("VG016",5),("RI001",120),("SP001",1)],
    instructions="1. اقلي البصل والثوم والزنجبيل والبهارات.\n2. أضف الدجاج والطماطم والحمص.\n3. ارفع نارًا · قلّب الزبادي.\n4. قدّم مع الأرز.",
    storage="ثلاجة 3 أيام.",reheat="هادئ بلا غلي الزبادي.",prep="نعم.",tips="الزبادي آخر خطوة.",
    subs="RI001 → 100 غ.")

add("lunch","r-031-oven-beef-kofta-plate.md",550,
    rid="LUN-031",title_ar="كفتة لحم بالفرن مع سلطة وبطاطس",en_name="Oven Beef Kofta Plate",
    cat_ar="غداء",tags=f"{T_LUN} · `Oven` · `Moderate Cost`",
    difficulty="متوسط",cost="متوسط",active="12 د",total="40 د",equipment="صينية فرن · ميزان",
    ings=[("BF001",160),("VG004",40),("VG022",15),("SP004",2),("SP003",2),("SP001",1),("EG001",25),("PO001",150),("VG007",120),("OL001",6),("SP002",1)],
    instructions="1. اخلط الكفتة وشكّل.\n2. ادهن الصينية · ضع الكفتة والبطاطس.\n3. اشوِ · قدّم مع سلطة.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="شكّل الكفتة مسبقًا.",tips="مفروم 90% قليل الدهن.",
    subs="PO001 → RI001 130 غ.")

add("lunch","r-032-chicken-orzo-light.md",540,
    rid="LUN-032",title_ar="دجاج ولسان عصفور خفيف",en_name="Chicken Orzo Light",
    cat_ar="غداء",tags=f"{T_LUN} · `Stovetop` · `Comfort Meal`",
    difficulty="متوسط",cost="متوسط",active="10 د",total="30 د",equipment="قدر عميق · ميزان",
    ings=[("CH001",170),("RI008",60),("WT001",200),("VG002",80),("VG010",50),("VG004",40),("OL001",7),("VG015",4),("FR005",8),("SP001",1),("SP002",1)],
    instructions="1. اقلي البصل والدجاج.\n2. أضف الأورزو والماء والخضار.\n3. اطبخ حتى ينضج اللسان · ليمون.",
    storage="ثلاجة يومين.",reheat="برشة ماء.",prep="نعم.",tips="الأورزو جاف وزنًا.",
    subs="RI008 → أرز جاف غير مدرج — استخدم RI001 150 غ مطبوخ بدلًا.")

add("lunch","r-033-turkey-burger-half-bun.md",480,
    rid="LUN-033",title_ar="برجر ديك رومي مشوي مع سلطة (نصف خبز)",en_name="Turkey Burger Half Bun",
    cat_ar="غداء",tags=f"{T_LUN} · `Grill` · `Office Friendly`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="شواية/مقلاة · ميزان",
    ings=[("TK002",160),("VG004",30),("SP003",2),("SP001",1),("RI010",40),("VG007",60),("VG005",50),("VG012",40),("DY001",40),("OL001",5),("SP002",1)],
    instructions="1. شكّل القرص مع البصل والبهارات.\n2. اشوِ بالزيت.\n3. نصف خبز + سلطة كبيرة + زبادي.",
    storage="القرص ثلاجة يومين.",reheat="مقلاة.",prep="شكّل مسبقًا.",tips="نصف خبز فقط.",
    subs="RI010 → خس فقط.")

add("lunch","r-034-canned-salmon-potato-salad.md",490,
    rid="LUN-034",title_ar="سلمون معلب مع بطاطس وسلطة",en_name="Canned Salmon Potato Salad",
    cat_ar="غداء",tags=f"{T_LUN} · `Pantry Meal` · `Office Friendly` · `Quick` · `No Cook`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="قدر بطاطس · ميزان",
    ings=[("FH004",140),("PO002",180),("VG006",80),("VG005",70),("DY001",40),("FR005",10),("VG028",5),("SP002",1),("OL001",3)],
    instructions="1. اسلق البطاطس · برّد.\n2. صفِّ السلمون.\n3. اخلط مع السلطة والزبادي.",
    storage="ثلاجة يوم.",reheat="لا.",prep="بطاطس جاهزة.",tips="صفِّ من الزيت إن كان بالزيت.",
    subs="FH004 → FH003.")

add("lunch","r-035-chicken-fajita-plate.md",530,
    rid="LUN-035",title_ar="فاهيتا دجاج منزلية مع أرز",en_name="Chicken Fajita Plate",
    cat_ar="غداء",tags=f"{T_LUN} · `Stovetop` · `Meal Prep`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="مقلاة واسعة · ميزان",
    ings=[("CH001",190),("VG003",150),("VG004",70),("OL001",8),("SP008",3),("SP004",3),("SP003",2),("RI001",120),("DY001",40),("FR005",8)],
    instructions="1. قلّب الدجاج والخضار بالبهارات.\n2. قدّم مع الأرز.\n3. زبادي وليمون.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة.",prep="نعم.",tips="بهارات بلا سكر.",
    subs="RI001 → RI009 40 غ (لا الاثنين).")

add("lunch","r-036-chicken-stuffed-peppers.md",520,
    rid="LUN-036",title_ar="فلفل محشو بدجاج وأرز خفيف",en_name="Chicken Stuffed Peppers",
    cat_ar="غداء",tags=f"{T_LUN} · `Oven` · `Meal Prep` · `Freezer Friendly`",
    difficulty="متوسط",cost="اقتصادي",active="15 د",total="50 د",equipment="صينية فرن · مقلاة · ميزان",
    ings=[("VG003",250),("CH004",150),("RI001",80),("VG004",40),("VG020",80),("OL001",7),("SP003",2),("SP004",2),("VG015",4),("SP001",1)],
    instructions="1. فوّغ الفلفل.\n2. اقلي المفروم والبصل · اخلط الأرز والصلصة.\n3. احشِ واخبز.",
    storage="ثلاجة 3 أيام · تجميد.",reheat="فرن.",prep="نعم.",tips="لا تُغرِق الحشوة بالأرز.",
    subs="RI001 → RI003 80 غ.")

add("lunch","r-037-chicken-broccoli-rice-prep.md",510,
    rid="LUN-037",title_ar="دجاج بروكلي وأرز — علبة التجهيز",en_name="Chicken Broccoli Rice Prep",
    cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Office Friendly` · `Beginner` · `Oven`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="صينية · قدر · ميزان · علب",
    ings=[("CH001",200),("RI001",140),("VG001",150),("OL001",7),("SP006",2),("SP003",2),("SP001",1),("SP002",1),("SA001",10)],
    instructions="1. اشوِ الدجاج بالتوابل والزيت.\n2. وزّن الأرز والبروكلي بالبخار.\n3. صويا/ليمون خفيف.",
    storage="ثلاجة 4 أيام.",reheat="مايكرو.",prep="أساس أسابيع التجهيز.",tips="لا تأخذ أرزًا حرًا من القدر.",
    subs="RI001 → PO002 180 غ.")

add("lunch","r-038-mediterranean-tuna-potato.md",470,
    rid="LUN-038",title_ar="تونة متوسطية مع بطاطس وزيتون",en_name="Mediterranean Tuna Potato",
    cat_ar="غداء",tags=f"{T_LUN} · `Cold Meal` · `Office Friendly` · `Stovetop`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="30 د",equipment="قدر · وعاء · ميزان",
    ings=[("FH003",130),("PO002",160),("EG003",55),("VG006",80),("VG005",70),("VG030",15),("OL001",5),("FR005",10),("VG022",5)],
    instructions="1. حضّر البطاطس والبيض مسبقًا.\n2. صفِّ التونة.\n3. اخلط مع الزيتون والليمون والخضار.",
    storage="ثلاجة يوم.",reheat="لا.",prep="بطاطس وبيض بداية الأسبوع.",tips="وزّن الزيتون.",
    subs="PO002 → LG001 120 غ · بدون بيض زد التونة 150 غ.")

add("lunch","r-039-light-chicken-teriyaki-rice.md",540,
    rid="LUN-039",title_ar="دجاج تيرياكي منزلي خفيف مع أرز",en_name="Light Chicken Teriyaki Rice",
    cat_ar="غداء",tags=f"{T_LUN} · `Stovetop` · `Meal Prep`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="مقلاة · ميزان",
    ings=[("CH001",190),("RI001",140),("VG001",120),("SA001",20),("SA005",8),("VG015",4),("VG016",4),("OL001",6),("SD002",3),("WT001",20)],
    instructions="1. اقلي الدجاج.\n2. اغلِ الصويا والعسل والثوم والزنجبيل والماء كثيفة قليلًا.\n3. قدّم مع الأرز والخضار ورش سمسم.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة.",prep="نعم.",tips="العسل موزون.",
    subs="SA005 → 5 غ لخفض سعرات.")

add("lunch","r-040-emergency-tuna-rice-cup.md",420,
    rid="LUN-040",title_ar="غداء طوارئ مكتبي: تونة وأرز",en_name="Emergency Tuna Rice Cup",
    cat_ar="غداء",tags=f"{T_LUN} · `Emergency Meal` · `Office Friendly` · `Quick` · `Pantry Meal` · `No Cook`",
    difficulty="سهل",cost="اقتصادي",active="3 د",total="3 د",equipment="ميزان أو كوب معلّم",
    ings=[("RI001",150),("FH003",120),("VG006",80),("FR005",5),("SP008",1),("OL001",3)],
    instructions="1. سخّن الأرز إن لزم.\n2. صفِّ التونة فوقه.\n3. خضار وليمون وشطة.",
    storage="مكونات درج المكتب.",reheat="الأرز فقط.",prep="تونة + كيس خضار في الدرج.",tips="تدرّب على وزن الأرز من البيت.",
    subs="RI001 → PO002 180 غ.")

print("LUN", sum(1 for r in RECIPES_DEF if r["id"].startswith("LUN")))

# ===================== DINNER =====================
T_DIN = "`Dinner` · `High Protein` · `Halal`"

add("dinner","r-001-grilled-chicken-zucchini-pepper.md",420,
    rid="DIN-001",title_ar="صدر دجاج مشوي مع كوسة وفلفل",en_name="Grilled Chicken Zucchini Pepper",
    cat_ar="عشاء",tags=f"{T_DIN} · `Lower Carb Option` · `Quick` · `Oven`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="صينية فرن أو شواية · ميزان",
    ings=[("CH001",200),("VG002",200),("VG003",150),("OL001",8),("VG015",6),("FR005",10),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. فرن 200°م.\n2. ادهن الدجاج والخضار بالزيت والتوابل.\n3. اشوِ 20–25 د.\n4. عصير ليمون عند التقديم.",
    storage="ثلاجة 3 أيام.",reheat="فرن أو مقلاة.",prep="قطّع الخضار صباحًا.",tips="أضف بطاطس 120 غ إن احتجت كاربًا في يومك.",
    subs="VG003 → VG001 150 غ.")

add("dinner","r-002-baked-white-fish-salad.md",380,
    rid="DIN-002",title_ar="سمك قد/بلطي بالفرن مع سلطة كبيرة",en_name="Baked White Fish Salad",
    cat_ar="عشاء",tags=f"{T_DIN} · `Quick` · `Light Evening` · `Oven`",
    difficulty="سهل",cost="متوسط",active="8 د",total="23 د",equipment="صينية فرن · وعاء سلطة · ميزان",
    ings=[("FH001",200),("VG007",90),("VG006",80),("VG005",80),("OL001",7),("VG015",4),("FR005",12),("VG028",5),("SP001",1),("SP002",1)],
    instructions="1. ادهن السمك بالزيت والثوم · فرن 190°م 12–15 د.\n2. حضّر السلطة · ليمون وشبت.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="قطّع السلطة مسبقًا.",tips="سلطة بدل بطاطس ليلًا.",
    subs="FH001 → SH001.")

add("dinner","r-003-turkey-meatballs-zucchini.md",450,
    rid="DIN-003",title_ar="كرات ديك رومي مع كوسة",en_name="Turkey Meatballs Zucchini",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Meal Prep`",
    difficulty="متوسط",cost="اقتصادي",active="12 د",total="35 د",equipment="مقلاة · ميزان",
    ings=[("TK002",180),("VG004",30),("VG015",5),("SP003",2),("SP004",2),("EG001",30),("VG002",220),("VG020",120),("OL001",6),("SP001",1)],
    instructions="1. شكّل الكرات.\n2. اقلي بالزيت ثم أضف الصلصة.\n3. قلّب شرائط الكوسة.",
    storage="ثلاجة 3 أيام.",reheat="قدر.",prep="شكّل مسبقًا.",tips="لا تزد البيض.",
    subs="VG002 → RI007 120 غ مطبوخ يوم كارب.")

add("dinner","r-004-garlic-shrimp-broccoli.md",360,
    rid="DIN-004",title_ar="جمبري بالثوم مع بروكلي",en_name="Garlic Shrimp Broccoli",
    cat_ar="عشاء",tags=f"{T_DIN} · `Quick` · `Stovetop` · `Lower Carb Option`",
    difficulty="سهل",cost="متوسط",active="8 د",total="18 د",equipment="مقلاة · ميزان",
    ings=[("SH001",200),("VG001",200),("OL001",8),("VG015",8),("FR005",10),("SP008",1),("SP001",1),("VG022",5)],
    instructions="1. بخّر/قلّب البروكلي.\n2. اقلي الجمبري بالثوم والزيت.\n3. ليمون وبقدونس.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="جمبري مفصول.",tips="لا تُبالغ في القلي.",
    subs="VG001 → VG011.")

add("dinner","r-005-beef-strips-arugula-salad.md",480,
    rid="DIN-005",title_ar="شرائح لحم مع سلطة جرجير",en_name="Beef Strips Arugula Salad",
    cat_ar="عشاء",tags=f"{T_DIN} · `Quick` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="10 د",total="20 د",equipment="مقلاة · ميزان",
    ings=[("BF002",150),("VG032",40),("VG007",40),("VG021",100),("VG006",60),("OL001",8),("FR005",10),("VG015",3),("SP001",1),("SP002",1),("DY007",8)],
    instructions="1. اقلي الشرائح سريعًا.\n2. رتّب السلطة.\n3. بارميزان وليمون.",
    storage="الثلاجة يوم للحم.",reheat="مقلاة ساخنة.",prep="قطّع اللحم مسبقًا.",tips="وزّن البارميزان.",
    subs="VG032 → VG007.")

add("dinner","r-006-chicken-veg-soup-bowl.md",400,
    rid="DIN-006",title_ar="وعاء شوربة دجاج وخضار",en_name="Chicken Veg Soup Bowl",
    cat_ar="عشاء",tags=f"{T_DIN} · `Comfort Meal` · `Light Evening` · `Stovetop`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="40 د",equipment="قدر · ميزان",
    ings=[("CH001",180),("VG010",80),("VG002",100),("VG026",50),("VG004",50),("WT001",400),("OL001",5),("VG015",4),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. اقلي البصل بزيت خفيف · أضف قطع الدجاج.\n2. أضف الخضار والماء والأعشاب · هادئ 20 د.",
    storage="ثلاجة 3 أيام · تجميد.",reheat="قدر.",prep="نعم.",tips="بروتين من قطع الدجاج لا من المرق وحده.",
    subs="VG026 → VG003.")

add("dinner","r-007-baked-salmon-asparagus.md",480,
    rid="DIN-007",title_ar="سلمون مخبوز مع هليون",en_name="Baked Salmon Asparagus",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Quick` · `Moderate Cost`",
    difficulty="سهل",cost="متوسط",active="8 د",total="25 د",equipment="صينية فرن · ميزان",
    ings=[("FH002",150),("VG017",180),("OL001",8),("FR005",10),("VG015",4),("VG028",3),("SP001",1),("SP002",1)],
    instructions="1. ادهن السلمون والهليون.\n2. اشوِ حتى ينضج.\n3. ليمون وشبت.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="هيّئ الصينية مسبقًا.",tips="VG011 بديل للهليون.",
    subs="VG017 → VG011.")

add("dinner","r-008-chicken-stuffed-zucchini.md",430,
    rid="DIN-008",title_ar="كوسة محشوة بدجاج",en_name="Chicken Stuffed Zucchini",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Meal Prep` · `Lower Carb Option`",
    difficulty="متوسط",cost="اقتصادي",active="15 د",total="45 د",equipment="صينية · مقلاة · ميزان",
    ings=[("VG002",300),("CH004",160),("VG004",40),("VG005",80),("OL001",7),("VG015",4),("SP003",2),("SP001",1),("DY012",20)],
    instructions="1. فوّغ الكوسة.\n2. اقلي الحشوة.\n3. احشِ ورش الجبن · اخبز.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="نعم.",tips="وزّن الجبن.",
    subs="DY012 → DY003 30 غ.")

add("dinner","r-009-egg-veg-leftover-chicken-skillet.md",410,
    rid="DIN-009",title_ar="مقلاة بيض وخضار وبقايا دجاج",en_name="Egg Veg Leftover Chicken Skillet",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Leftover Friendly` · `Quick`",
    difficulty="سهل",cost="اقتصادي",active="8 د",total="15 د",equipment="مقلاة · ميزان",
    ings=[("EG001",110),("EG002",60),("CH002",80),("VG009",60),("VG003",100),("OL001",6),("SP003",1),("SP001",1)],
    instructions="1. قلّب الخضار والدجاج بالزيت.\n2. صب البيض والبياض.\n3. غطِّ حتى ينضج.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="بقايا دجاج جاهزة.",tips="لا تزد الزيت.",
    subs="VG003 → VG002.")

add("dinner","r-010-light-teriyaki-cauli-rice.md",400,
    rid="DIN-010",title_ar="تيرياكي خفيف مع أرز قرنبيط",en_name="Light Teriyaki Cauli Rice",
    cat_ar="عشاء",tags=f"{T_DIN} · `Lower Carb Option` · `Stovetop`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="مقلاة · ميزان",
    ings=[("CH001",190),("VG014",200),("SA001",18),("SA005",6),("OL001",7),("VG015",4),("VG016",4),("VG027",20),("WT001",15)],
    instructions="1. اقلي الدجاج.\n2. اصنع الصوص الخفيف.\n3. قلّب أرز القرنبيط والبصل الأخضر.",
    storage="ثلاجة يومين.",reheat="مقلاة.",prep="نعم.",tips="عسل موزون.",
    subs="VG014 → RI001 100 غ.")

add("dinner","r-011-skinless-thigh-salad-roots.md",520,
    rid="DIN-011",title_ar="فخذ بلا جلد مع سلطة وجذور",en_name="Skinless Thigh Salad Roots",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="45 د",equipment="صينية · ميزان",
    ings=[("CH003",200),("VG010",100),("VG007",80),("OL001",8),("VG015",3),("SP007",3),("FR005",10),("SP001",1),("SP002",1)],
    instructions="1. اشوِ الفخذ والجزر.\n2. قدّم مع سلطة ليمون.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="قطّع الجزر.",tips="دهون الفخذ محسوبة.",
    subs="CH003 → CH001.")

add("dinner","r-012-light-chicken-mushroom-skillet.md",440,
    rid="DIN-012",title_ar="مقلاة دجاج وفطر خفيفة",en_name="Light Chicken Mushroom Skillet",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Comfort Meal`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="مقلاة · ميزان",
    ings=[("CH001",190),("VG009",150),("VG004",50),("DY001",80),("OL001",7),("VG015",5),("WT001",40),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. اقلي الدجاج والفطر والبصل.\n2. أضف مرق خفيف.\n3. ارفع نارًا · قلّب الزبادي.",
    storage="ثلاجة يومين.",reheat="هادئ.",prep="نعم.",tips="لا تغلي بعد الزبادي.",
    subs="DY001 → DY011.")

add("dinner","r-013-fish-en-papillote.md",390,
    rid="DIN-013",title_ar="سمك بورق الزبدة (إن بابيوط)",en_name="Fish en Papillote",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Quick` · `Light Evening`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="ورق زبدة · صينية · ميزان",
    ings=[("FH001",190),("VG002",100),("VG021",80),("VG003",60),("OL001",6),("VG015",4),("FR005",20),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. لفّ السمك والخضار بالزيت والثوم.\n2. اخبز حتى ينفتح البخار.\n3. ليمون.",
    storage="فورًا.",reheat="لا يُفضل.",prep="لفّ مسبقًا وبرّد ساعة.",tips="الليمون شرائح ضمن الوزن.",
    subs="FH001 → FH002 150 غ.")

add("dinner","r-014-sheet-pan-chicken-peppers.md",450,
    rid="DIN-014",title_ar="صينية دجاج وفلفل",en_name="Sheet Pan Chicken Peppers",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Meal Prep` · `Quick`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="35 د",equipment="صينية فرن · ميزان",
    ings=[("CH001",190),("VG003",180),("VG004",80),("VG002",100),("OL001",8),("SP003",3),("SP004",2),("SP001",1)],
    instructions="1. وزّع الكل على الصينية بالزيت والبهارات.\n2. اشوِ حتى ينضج الدجاج.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="ممتاز.",tips="صينية واحدة = تنظيف أقل.",
    subs="VG002 اختياري.")

add("dinner","r-015-fish-tomato-sauce-veg.md",400,
    rid="DIN-015",title_ar="سمك بصلصة طماطم وخضار",en_name="Fish Tomato Sauce Veg",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Light Evening`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="مقلاة عميقة · ميزان",
    ings=[("FH001",200),("VG020",180),("VG003",80),("VG002",80),("VG004",40),("OL001",7),("VG015",5),("SP004",2),("SP001",1),("SP002",1)],
    instructions="1. حمّس البصل والخضار.\n2. أضف الصلصة.\n3. أنضِج السمك داخل الصلصة.",
    storage="ثلاجة يومين.",reheat="هادئ.",prep="نعم.",tips="لا تقلِ السمك مسبقًا بزيت إضافي.",
    subs="FH001 → SH001.")

add("dinner","r-016-chicken-lettuce-fajita.md",390,
    rid="DIN-016",title_ar="فاهيتا دجاج في خس",en_name="Chicken Lettuce Fajita",
    cat_ar="عشاء",tags=f"{T_DIN} · `Lower Carb Option` · `Stovetop` · `Quick`",
    difficulty="سهل",cost="متوسط",active="10 د",total="20 د",equipment="مقلاة · ميزان",
    ings=[("CH001",190),("VG003",100),("VG004",100),("VG007",80),("OL001",7),("SP008",3),("SP004",3),("DY001",40),("FR005",8)],
    instructions="1. قلّب الدجاج والفلفل والبصل.\n2. لفّ في أوراق خس.\n3. زبادي وليمون.",
    storage="الحشوة ثلاجة يومين.",reheat="الحشوة فقط.",prep="نعم.",tips="بلا تورتيلا ليلًا.",
    subs="VG007 → RI009 40 غ.")

add("dinner","r-017-honey-mustard-chicken-broccoli.md",430,
    rid="DIN-017",title_ar="دجاج عسل وخردل مع بروكلي",en_name="Honey Mustard Chicken Broccoli",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Quick`",
    difficulty="سهل",cost="متوسط",active="8 د",total="30 د",equipment="صينية · ميزان",
    ings=[("CH001",200),("VG001",200),("SA002",15),("SA005",8),("OL001",6),("VG015",4),("SP001",1),("SP002",1)],
    instructions="1. ادهن الدجاج بالخردل والعسل والزيت.\n2. اشوِ مع البروكلي.",
    storage="ثلاجة يومين.",reheat="فرن.",prep="نعم.",tips="وزّن العسل.",
    subs="SA005 → 5 غ.")

add("dinner","r-018-dinner-lentils-grilled-chicken.md",480,
    rid="DIN-018",title_ar="عدس مع دجاج مشوي للعشاء",en_name="Dinner Lentils Grilled Chicken",
    cat_ar="عشاء",tags=f"{T_DIN} · `High Fiber` · `Meal Prep`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="35 د",equipment="شواية/فرن · قدر · ميزان",
    ings=[("CH001",150),("LG002",180),("VG004",40),("VG005",80),("OL001",7),("SP004",2),("VG015",4),("FR005",8),("SP001",1)],
    instructions="1. اشوِ الدجاج.\n2. أدفئ العدس مع البصل والطماطم.\n3. ليمون.",
    storage="ثلاجة 3 أيام.",reheat="منفصل.",prep="نعم.",tips="عدس مطبوخ وزنًا.",
    subs="LG002 → LG005.")

add("dinner","r-019-light-beef-keema-veg.md",460,
    rid="DIN-019",title_ar="كيما لحم خفيفة بخضار",en_name="Light Beef Keema Veg",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Meal Prep`",
    difficulty="متوسط",cost="متوسط",active="10 د",total="30 د",equipment="مقلاة · ميزان",
    ings=[("BF001",160),("VG004",60),("VG005",100),("VG033",80),("VG010",60),("OL001",7),("SP004",3),("SP010",3),("VG015",4),("VG016",4),("SP001",1)],
    instructions="1. اقلي البصل والمفروم.\n2. أضف البهارات والخضار والبازيلاء.\n3. هادئ حتى ينضج.",
    storage="ثلاجة 3 أيام · تجميد.",reheat="مقلاة.",prep="نعم.",tips="بدون أرز ليلًا أو أضفه محسوبًا.",
    subs="BF001 → TK002.")

add("dinner","r-020-zaatar-chicken-yogurt-salad.md",440,
    rid="DIN-020",title_ar="دجاج زعتر مع سلطة وزبادي",en_name="Zaatar Chicken Yogurt Salad",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Quick`",
    difficulty="سهل",cost="متوسط",active="10 د",total="30 د",equipment="صينية · ميزان",
    ings=[("CH001",200),("SP009",6),("OL001",8),("FR005",12),("VG007",80),("VG006",70),("VG005",70),("DY001",60),("VG015",3),("SP001",1)],
    instructions="1. ادهن الدجاج بزعتر وزيت وليمون.\n2. اشوِ.\n3. سلطة + زبادي بالثوم.",
    storage="ثلاجة يومين.",reheat="الدجاج.",prep="نعم.",tips="وزّن الزعتر.",
    subs="SP009 → SP007.")

add("dinner","r-021-shrimp-zucchini-skillet.md",350,
    rid="DIN-021",title_ar="مقلاة جمبري وكوسة",en_name="Shrimp Zucchini Skillet",
    cat_ar="عشاء",tags=f"{T_DIN} · `Quick` · `Stovetop` · `Lower Carb Option`",
    difficulty="سهل",cost="متوسط",active="8 د",total="18 د",equipment="مقلاة · ميزان",
    ings=[("SH001",190),("VG002",220),("OL001",7),("VG015",6),("FR005",10),("SP008",1),("SP001",1),("VG022",5)],
    instructions="1. قلّب الكوسة.\n2. أضف الجمبري والثوم.\n3. ليمون وبقدونس.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="نعم.",tips="سكر الكوسة يزيد بسرعة — لا تُبالغ.",
    subs="SH001 → FH001.")

add("dinner","r-022-light-chicken-eggplant-bake.md",450,
    rid="DIN-022",title_ar="صينية دجاج وباذنجان خفيفة",en_name="Light Chicken Eggplant Bake",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Meal Prep`",
    difficulty="متوسط",cost="اقتصادي",active="12 د",total="45 د",equipment="صينية · مقلاة · ميزان",
    ings=[("VG013",250),("CH004",160),("VG020",150),("VG004",50),("OL001",10),("VG015",5),("SP003",2),("SP004",2),("SP001",1)],
    instructions="1. اشوِ شرائح الباذنجان بزيت موزون.\n2. اقلي المفروم والصلصة.\n3. طبّق واخبز.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="نعم.",tips="الباذنجان يشرب الزيت — التزم بالوزن.",
    subs="CH004 → TK002.")

add("dinner","r-023-cabbage-chicken-stew.md",420,
    rid="DIN-023",title_ar="يخنة ملفوف ودجاج",en_name="Cabbage Chicken Stew",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Comfort Meal` · `High Fiber`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="40 د",equipment="قدر · ميزان",
    ings=[("CH001",180),("VG012",250),("VG004",50),("VG010",60),("VG005",100),("OL001",7),("VG015",4),("SP004",2),("SP003",1),("WT001",150),("SP001",1)],
    instructions="1. اقلي البصل والدجاج.\n2. أضف الملفوف والخضار والماء والبهارات.\n3. هادئ حتى يلين.",
    storage="ثلاجة 4 أيام · تجميد.",reheat="قدر.",prep="ممتاز.",tips="حجم كبير بسعرات مضبوطة.",
    subs="VG012 → VG014.")

add("dinner","r-024-warm-tuna-veg-quinoa.md",430,
    rid="DIN-024",title_ar="تونة دافئة مع خضار وكينوا",en_name="Warm Tuna Veg Quinoa",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Quick`",
    difficulty="سهل",cost="اقتصادي",active="8 د",total="20 د",equipment="مقلاة · ميزان",
    ings=[("FH003",140),("RI003",90),("VG002",100),("VG003",100),("OL001",6),("VG015",4),("FR005",8),("SP001",1),("SP002",1)],
    instructions="1. قلّب الخضار.\n2. أضف التونة المصفاة.\n3. قدّم مع كينوا.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="كينوا مسبقة.",tips="صفِّ التونة.",
    subs="RI003 → RI001.")

add("dinner","r-025-savory-cottage-egg-roast-veg.md",400,
    rid="DIN-025",title_ar="قريش وبيض وخضار مشوية",en_name="Savory Cottage Egg Roast Veg",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Contains Dairy` · `Contains Eggs`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="35 د",equipment="صينية · ميزان",
    ings=[("DY003",180),("EG001",110),("VG003",80),("VG002",90),("VG004",80),("OL001",7),("SP007",2),("SP002",1),("VG005",80)],
    instructions="1. اشوِ الخضار بالزيت.\n2. اقلي/اخبز البيض.\n3. قدّم مع القريش.",
    storage="ثلاجة يوم.",reheat="الخضار فقط.",prep="قطّع الخضار.",tips="عشاء عالي بروتين بلا لحم.",
    subs="DY003 → DY001.")

add("dinner","r-026-turkey-mince-cabbage.md",390,
    rid="DIN-026",title_ar="مفروم رومي مع ملفوف",en_name="Turkey Mince Cabbage",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Lower Carb Option` · `Meal Prep`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="25 د",equipment="مقلاة واسعة · ميزان",
    ings=[("TK002",180),("VG012",250),("VG004",50),("OL001",7),("SA001",12),("VG015",5),("VG016",3),("SP002",1)],
    instructions="1. اقلي المفروم والبصل.\n2. أضف الملفوف والصويا والثوم والزنجبيل.\n3. غطِّ حتى يلين.",
    storage="ثلاجة 3 أيام.",reheat="مقلاة.",prep="نعم.",tips="بديل آسيوي خفيف كارب.",
    subs="TK002 → CH004.")

add("dinner","r-027-light-pesto-chicken-tomatoes.md",460,
    rid="DIN-027",title_ar="دجاج بيستو خفيف مع طماطم",en_name="Light Pesto Chicken Tomatoes",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Moderate Cost`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="مقلاة · ميزان",
    ings=[("CH001",200),("VG021",150),("VG031",15),("OL001",10),("VG015",3),("DY007",8),("NT001",6),("SP001",1)],
    instructions="1. اطحن بيستو خفيف.\n2. اقلي الدجاج.\n3. أضف الطماطم والبيستو.",
    storage="ثلاجة يومين.",reheat="خفيف.",prep="البيستو مسبق.",tips="وزّن الزيت.",
    subs="NT001 → SD002.")

add("dinner","r-028-tuna-steak-salad.md",420,
    rid="DIN-028",title_ar="ستيك سمك تونة مع سلطة",en_name="Tuna Steak Salad",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Quick` · `Moderate Cost`",
    difficulty="متوسط",cost="متوسط",active="8 د",total="18 د",equipment="مقلاة ساخنة · ميزان",
    ings=[("FH005",160),("VG007",100),("VG006",50),("VG005",50),("OL001",8),("SA001",10),("SD002",3),("FR005",6),("SP001",1)],
    instructions="1. جفّف ستيك التونة.\n2. اقلي سريعًا بالزيت مع صويا وسمسم.\n3. قدّم مع سلطة 200 غ.",
    storage="فورًا.",reheat="لا.",prep="سلطة جاهزة.",tips="وسط وردي مقبول إن كانت الجودة جيدة.",
    subs="FH005 → FH003 160 غ كبديل علب.")

add("dinner","r-029-paprika-chicken-small-potato.md",500,
    rid="DIN-029",title_ar="دجاج بابريكا مع بطاطس صغيرة",en_name="Paprika Chicken Small Potato",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Meal Prep`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="40 د",equipment="صينية · ميزان",
    ings=[("CH001",190),("PO001",120),("VG003",100),("VG004",80),("OL001",8),("SP003",4),("VG015",4),("SP001",1)],
    instructions="1. ادهن الكل ببابريكا وزيت.\n2. اشوِ حتى ينضج.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="نعم.",tips="بطاطس قليلة ليلًا.",
    subs="PO001 → VG001 150 غ.")

add("dinner","r-030-stuffed-mushrooms-chicken-cottage.md",380,
    rid="DIN-030",title_ar="فطر محشو بدجاج وقريش",en_name="Stuffed Mushrooms Chicken Cottage",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Lower Carb Option`",
    difficulty="متوسط",cost="متوسط",active="12 د",total="35 د",equipment="صينية · ميزان",
    ings=[("VG009",200),("CH004",120),("DY003",100),("VG004",30),("OL001",6),("VG015",3),("SP007",2),("SP001",1),("SP002",1)],
    instructions="1. فرّغ قبعات الفطر.\n2. اخلط الحشوة.\n3. احشِ واخبز.",
    storage="ثلاجة يومين.",reheat="فرن.",prep="نعم.",tips="وزّن القريش.",
    subs="CH004 → TK002.")

add("dinner","r-031-light-beef-stew-portion.md",480,
    rid="DIN-031",title_ar="يخنة لحم خفيفة الحجم",en_name="Light Beef Stew Portion",
    cat_ar="عشاء",tags=f"{T_DIN} · `Batch Cook` · `Freezer Friendly` · `Comfort Meal` · `Stovetop`",
    difficulty="متوسط",cost="متوسط",active="15 د",total="75 د",equipment="قدر ثقيل · ميزان",
    ings=[("BF002",280),("PO001",200),("VG010",160),("VG004",100),("VG026",80),("VG005",150),("OL001",12),("WT001",400),("SP007",3),("SP001",2),("SP002",1)],
    servings=2,
    instructions="1. قدر لحصتين: اقلي اللحم بالزيت.\n2. أضف الخضار والماء.\n3. هادئ ساعة · وزّن الحصة ليلًا.",
    storage="ثلاجة 4 أيام · تجميد.",reheat="قدر.",prep="ممتاز.",tips="لا تغرف بالعين.",
    subs="BF002 → CH001.")

add("dinner","r-032-garlic-soy-chicken-green-beans.md",400,
    rid="DIN-032",title_ar="دجاج ثوم وصويا مع فاصوليا خضراء",en_name="Garlic Soy Chicken Green Beans",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Quick` · `Lower Carb Option`",
    difficulty="سهل",cost="متوسط",active="8 د",total="20 د",equipment="مقلاة · ميزان",
    ings=[("CH001",190),("VG011",200),("OL001",7),("SA001",15),("VG015",8),("VG016",4),("WT001",20)],
    instructions="1. قلّب الدجاج.\n2. أضف الفاصوليا والثوم والزنجبيل والصويا.\n3. رشة ماء للبخار.",
    storage="ثلاجة يومين.",reheat="مقلاة.",prep="نعم.",tips="صويا خفيفة.",
    subs="VG011 → VG001.")

add("dinner","r-033-turkey-burger-lettuce-dinner.md",370,
    rid="DIN-033",title_ar="برجر رومي في خس",en_name="Turkey Burger Lettuce Dinner",
    cat_ar="عشاء",tags=f"{T_DIN} · `Grill` · `Lower Carb Option` · `Quick`",
    difficulty="سهل",cost="متوسط",active="8 د",total="20 د",equipment="شواية/مقلاة · ميزان",
    ings=[("TK002",170),("VG004",25),("SP003",2),("SP001",1),("VG007",80),("VG005",60),("VG004",40),("DY001",40),("OL001",5)],
    instructions="1. شكّل القرص.\n2. اشوِ بالزيت.\n3. لفّ بخس مع طماطم وزبادي — بلا خبز.",
    storage="القرص ثلاجة يومين.",reheat="مقلاة.",prep="شكّل مسبقًا.",tips="عشاء بلا خبز.",
    subs="VG007 → RI010 40 غ.")

add("dinner","r-034-grilled-fish-light-tahini-salad.md",450,
    rid="DIN-034",title_ar="سمك مشوي مع سلطة وتحينة خفيفة",en_name="Grilled Fish Light Tahini Salad",
    cat_ar="عشاء",tags=f"{T_DIN} · `Quick` · `Grill`",
    difficulty="سهل",cost="متوسط",active="10 د",total="25 د",equipment="شواية/فرن · ميزان",
    ings=[("FH001",200),("VG007",80),("VG006",70),("VG005",70),("SA004",12),("WT001",20),("FR005",15),("OL001",6),("VG015",3),("SP001",1)],
    instructions="1. اشوِ السمك بزيت وملح.\n2. خفّف الطحينة بماء وليمون وثوم.\n3. سلطة + تحينة موزونة.",
    storage="ثلاجة يوم.",reheat="السمك خفيف.",prep="تحينة مسبقة.",tips="التحينة بالجرام.",
    subs="SA004 → DY001 40 غ.")

add("dinner","r-035-dinner-shakshuka-protein.md",420,
    rid="DIN-035",title_ar="شكشوكة عشاء عالية البروتين",en_name="Dinner Protein Shakshuka",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Contains Eggs`",
    difficulty="سهل",cost="اقتصادي",active="10 د",total="25 د",equipment="مقلاة بغطاء · ميزان",
    ings=[("EG001",55),("EG002",90),("CH002",80),("VG005",200),("VG003",80),("VG004",50),("OL001",7),("VG015",3),("SP004",2),("SP003",1),("SP001",1)],
    instructions="1. حمّس البصل والفلفل.\n2. أضف الطماطم والبهارات والدجاج.\n3. اكسر البيض/البياض واغطِّ.",
    storage="ثلاجة يوم.",reheat="خفيف.",prep="دجاج مسبق.",tips="بياض يرفع البروتين بلا دهون كثيرة.",
    subs="CH002 → CH001 يُطهى أولًا.")

add("dinner","r-036-mint-yogurt-chicken-cucumber.md",430,
    rid="DIN-036",title_ar="دجاج بزبادي ونعناع مع خيار",en_name="Mint Yogurt Chicken Cucumber",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Quick`",
    difficulty="سهل",cost="متوسط",active="10 د",total="35 د",equipment="صينية · ميزان",
    ings=[("CH001",200),("DY001",50),("DY001",40),("VG029",8),("VG015",5),("FR005",12),("VG006",150),("OL001",5),("SP004",2),("SP001",1)],
    instructions="1. تبل الدجاج بزبادي 50 غ ونعناع وثوم وليمون.\n2. اشوِ.\n3. قدّم مع خيار وزبادي 40 غ.",
    storage="ثلاجة يومين.",reheat="الدجاج.",prep="تتبيل مسبق.",tips="وزّن الزبادي مرتين في الجدول.",
    subs="VG029 → VG022.")

add("dinner","r-037-dinner-spinach-mushroom-omelette.md",360,
    rid="DIN-037",title_ar="أومليت سبانخ وفطر للعشاء",en_name="Dinner Spinach Mushroom Omelette",
    cat_ar="عشاء",tags=f"{T_DIN} · `Stovetop` · `Contains Eggs` · `Quick`",
    difficulty="سهل",cost="اقتصادي",active="5 د",total="15 د",equipment="مقلاة · ميزان",
    ings=[("EG001",110),("EG002",90),("VG008",80),("VG009",100),("DY012",25),("OL001",5),("SP001",1),("SP002",1)],
    instructions="1. ذبل السبانخ والفطر.\n2. صب البيض والبياض.\n3. رش الجبن الخفيف واطوِ.",
    storage="فورًا.",reheat="خفيف.",prep="قطّع الفطر.",tips="عشاء سريع عالي بروتين.",
    subs="DY012 → DY003 40 غ.")

add("dinner","r-038-chicken-celery-apple-salad.md",410,
    rid="DIN-038",title_ar="سلطة دجاج وكرفس وتفاح",en_name="Chicken Celery Apple Salad",
    cat_ar="عشاء",tags=f"{T_DIN} · `No Cook` · `Quick` · `Cold Meal`",
    difficulty="سهل",cost="متوسط",active="8 د",total="8 د",equipment="وعاء · ميزان",
    ings=[("CH002",170),("VG026",80),("FR001",100),("DY001",70),("SA002",8),("NT001",10),("FR005",8),("SP001",1)],
    instructions="1. قطّع الدجاج والكرفس والتفاح.\n2. اخلط مع الزبادي والخردل.\n3. لوز فوق الوجه.",
    storage="ثلاجة يوم.",reheat="لا.",prep="دجاج مسبق.",tips="وزّن اللوز.",
    subs="NT001 → احذف لخفض سعرات.")

add("dinner","r-039-turkey-zucchini-boats.md",420,
    rid="DIN-039",title_ar="قوارب كوسة بمفروم رومي",en_name="Turkey Zucchini Boats",
    cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Meal Prep` · `Lower Carb Option`",
    difficulty="متوسط",cost="اقتصادي",active="12 د",total="40 د",equipment="صينية · مقلاة · ميزان",
    ings=[("VG002",300),("TK002",170),("VG004",40),("VG005",80),("OL001",7),("VG015",4),("SP003",2),("SP001",1),("DY012",20)],
    instructions="1. فوّغ الكوسة.\n2. اقلي الحشوة.\n3. احشِ ورش الجبن · اخبز.",
    storage="ثلاجة 3 أيام.",reheat="فرن.",prep="نعم.",tips="شبيه DIN-008 باختلاف البروتين.",
    subs="TK002 → CH004.")

add("dinner","r-040-emergency-yogurt-tuna-dinner.md",340,
    rid="DIN-040",title_ar="عشاء طوارئ: زبادي وتونة",en_name="Emergency Yogurt Tuna Dinner",
    cat_ar="عشاء",tags=f"{T_DIN} · `Emergency Meal` · `Quick` · `No Cook`",
    difficulty="سهل",cost="اقتصادي",active="2 د",total="2 د",equipment="وعاء · ميزان",
    ings=[("DY001",180),("FH003",120),("VG006",100),("FR005",8),("SP008",1),("SP001",1)],
    instructions="1. اخلط الزبادي والتونة والليمون.\n2. خيار على الجانب.\n3. كل فورًا.",
    storage="لا.",reheat="لا.",prep="علب تونة جاهزة.",tips="طوارئ فقط.",
    subs="DY001 → DY011.")

# Fix DIN-011 salad weight + DIN-033 duplicate onion merge + DIN-036 double DY001 OK
# Rewrite DIN-011 entry: find and we already added wrong - patch via post-filter below

# ===================== WRITE + INDEX =====================
import json

# Correct DIN-011 ings if present
for r in RECIPES_DEF:
    if r["id"] == "DIN-011":
        ings = [("CH003",200),("VG010",100),("VG007",150),("OL001",8),("VG015",3),("SP007",3),("FR005",10),("SP001",1),("SP002",1)]
        text, kcal, prot = card(
            rid="DIN-011",title_ar="فخذ بلا جلد مع سلطة وجذور",en_name="Skinless Thigh Salad Roots",
            cat_ar="عشاء",tags=f"{T_DIN} · `Oven` · `Meal Prep` · `Budget`",
            difficulty="سهل",cost="اقتصادي",active="10 د",total="45 د",equipment="صينية فرن · ميزان",
            ings=ings,
            instructions="1. اشوِ الفخذ والجزر.\n2. قدّم مع سلطة كبيرة وليمون.",
            storage="ثلاجة 3 أيام.",reheat="فرن.",prep="قطّع الجزر.",tips="دهون الفخذ محسوبة.",
            subs="CH003 → CH001.",
        )
        r.update({"text": text, "new_kcal": kcal, "new_p": prot, "old_kcal": 520})
    if r["id"] == "DIN-033":
        ings = [("TK002",170),("VG004",65),("SP003",2),("SP001",1),("VG007",80),("VG005",60),("DY001",40),("OL001",5)]
        text, kcal, prot = card(
            rid="DIN-033",title_ar="برجر رومي في خس",en_name="Turkey Burger Lettuce Dinner",
            cat_ar="عشاء",tags=f"{T_DIN} · `Grill` · `Lower Carb Option` · `Quick`",
            difficulty="سهل",cost="متوسط",active="8 د",total="20 د",equipment="شواية/مقلاة · ميزان",
            ings=ings,
            instructions="1. شكّل القرص مع البصل.\n2. اشوِ بالزيت.\n3. لفّ بخس مع طماطم وزبادي — بلا خبز.",
            storage="القرص ثلاجة يومين.",reheat="مقلاة.",prep="شكّل مسبقًا.",tips="عشاء بلا خبز.",
            subs="VG007 → RI010 40 غ.",
        )
        r.update({"text": text, "new_kcal": kcal, "new_p": prot})
    if r["id"] == "LUN-019":
        # tomatoes canned
        ings = [("TK002",300),("LG009",240),("VG020",300),("VG004",100),("VG003",100),("OL001",10),("VG015",10),("SP008",4),("SP004",4),("SP001",2),("RI001",200)]
        text, kcal, prot = card(
            rid="LUN-019",title_ar="تشيلي رومي خفيف مع أرز",en_name="Light Turkey Chili Rice",
            cat_ar="غداء",tags=f"{T_LUN} · `Meal Prep` · `Freezer Friendly` · `Batch Cook` · `Stovetop`",
            difficulty="متوسط",cost="اقتصادي",active="12 د",total="47 د",equipment="قدر كبير · ميزان",
            ings=ings,servings=2,
            instructions="1. اقلي البصل والفلفل · أضف المفروم.\n2. أضف الثوم والبهارات والطماطم والفاصوليا · 25 د.\n3. قسّم لحصتين · كل حصة مع 100 غ أرز (الدفعة تتضمن 200 غ أرز).",
            storage="ثلاجة 4 أيام · تجميد التشيلي بلا أرز.",reheat="قدر · الأرز منفصل.",prep="ممتاز.",tips="القيم لحصة واحدة من حصتين.",
            subs="TK002 → CH004 · RI001 → PO002 150 غ للحصة.",
        )
        r.update({"text": text, "new_kcal": kcal, "new_p": prot})

# Validate master IDs
missing = set()
for r in RECIPES_DEF:
    for line in r["text"].splitlines():
        if re.match(r"\| [A-Z]{2,5}\d{3} ", line):
            iid = line.split("|")[1].strip().split()[0]
            if iid not in MASTER_D:
                missing.add(iid)
if missing:
    raise SystemExit(f"Missing MASTER IDs: {missing}")

# Write recipes
significant = []
for r in RECIPES_DEF:
    r["path"].write_text(r["text"], encoding="utf-8")
    if r["old_kcal"] and abs(r["new_kcal"] - r["old_kcal"]) / r["old_kcal"] > 0.15:
        significant.append((r["id"], r["old_kcal"], r["new_kcal"], round(100 * (r["new_kcal"] - r["old_kcal"]) / r["old_kcal"], 1)))

# Update recipe-index kcal/P for BRK/LUN/DIN
idx = INDEX.read_text(encoding="utf-8")
by_id = {r["id"]: r for r in RECIPES_DEF}

def repl_row(match):
    rid = match.group(1)
    if rid not in by_id:
        return match.group(0)
    r = by_id[rid]
    # | ID | Name | Cat | kcal | Protein | ...
    parts = match.group(0).split("|")
    # parts[0] empty, [1] ID, [2] name, [3] cat, [4] kcal, [5] protein
    parts[4] = f" {r['new_kcal']} "
    # protein may be int or 1 decimal string
    parts[5] = f" {r['new_p']} "
    return "|".join(parts)

idx2 = re.sub(
    r"^\| (BRK|LUN|DIN)-\d{3} \|.*$",
    repl_row,
    idx,
    flags=re.M,
)
INDEX.write_text(idx2, encoding="utf-8")

report = {
    "updated": len(RECIPES_DEF),
    "brk": sum(1 for r in RECIPES_DEF if r["id"].startswith("BRK")),
    "lun": sum(1 for r in RECIPES_DEF if r["id"].startswith("LUN")),
    "din": sum(1 for r in RECIPES_DEF if r["id"].startswith("DIN")),
    "kcal_change_gt_15pct": significant,
}
(ROOT / "book" / "_brk_lun_din_convert_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
print("DONE", len(RECIPES_DEF))
