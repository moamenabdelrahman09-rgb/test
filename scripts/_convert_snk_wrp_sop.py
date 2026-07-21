# -*- coding: utf-8 -*-
"""Convert SNK/WRP/SOP legacy estimate nutrition → MASTER worksheets."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"d:\work\projects\Project-Atlas")
MASTER_PATH = ROOT / "dictionary" / "MASTER.md"
RECIPES = ROOT / "book" / "part-04-recipes"
INDEX = ROOT / "book" / "recipe-index.md"


def load_master() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for line in MASTER_PATH.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| ID") or line.startswith("|----"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 9:
            continue
        iid = parts[0]
        if not re.match(r"^[A-Z]{2}\d{3}$", iid):
            continue
        out[iid] = {
            "en": parts[1],
            "ar": parts[2],
            "state": parts[3],
            "kcal": float(parts[4]),
            "p": float(parts[5]),
            "c": float(parts[6]),
            "f": float(parts[7]),
            "fib": float(parts[8]),
        }
    return out


MASTER = load_master()


def fmt_num(x: float, kind: str = "g") -> str:
    if kind == "kcal":
        return str(int(round(x)))
    if kind == "p":
        r = round(x, 1)
        if abs(r - round(r)) < 1e-9:
            return str(int(round(r)))
        return f"{r:.1f}"
    r = round(x, 1)
    if abs(r - round(r)) < 1e-9:
        return str(int(round(r)))
    return f"{r:.1f}"


def worksheet(rows: list[tuple[str, float]]) -> tuple[str, dict]:
    lines = ["| ID | g | kcal | P | C | F | Fib |", "|----|--:|-----:|--:|--:|--:|----:|"]
    tot = {"kcal": 0.0, "p": 0.0, "c": 0.0, "f": 0.0, "fib": 0.0, "g": 0.0}
    for iid, g in rows:
        m = MASTER[iid]
        k = m["kcal"] * g / 100
        p = m["p"] * g / 100
        c = m["c"] * g / 100
        f = m["f"] * g / 100
        fib = m["fib"] * g / 100
        tot["kcal"] += k
        tot["p"] += p
        tot["c"] += c
        tot["f"] += f
        tot["fib"] += fib
        tot["g"] += g
        lines.append(
            f"| {iid} | {fmt_num(g)} | {fmt_num(k, 'kcal')} | {fmt_num(p)} | {fmt_num(c)} | {fmt_num(f)} | {fmt_num(fib)} |"
        )
    lines.append(
        f"| **T** | | **{fmt_num(tot['kcal'], 'kcal')}** | **{fmt_num(tot['p'])}** | **{fmt_num(tot['c'])}** | **{fmt_num(tot['f'])}** | **{fmt_num(tot['fib'])}** |"
    )
    return "\n".join(lines), tot


def per_serving_line(tot: dict) -> str:
    return (
        f"لكل حصة: **{fmt_num(tot['kcal'], 'kcal')} kcal · P{fmt_num(tot['p'], 'p')} · "
        f"C{fmt_num(tot['c'])} · F{fmt_num(tot['f'])} · Fiber{fmt_num(tot['fib'])}**"
    )


def ingredients_table(rows: list[tuple[str, float]]) -> str:
    lines = ["| ID | Ingredient | State | g |", "|----|------------|-------|--:|"]
    for iid, g in rows:
        m = MASTER[iid]
        lines.append(f"| {iid} | {m['en']} | {m['state']} | {fmt_num(g)} |")
    return "\n".join(lines)


def card(
    rid: str,
    title_ar: str,
    title_en: str,
    category: str,
    tags: list[str],
    equipment: str,
    ingredients: list[tuple[str, float]],
    instructions: str,
    storage: str,
    reheat: str,
    meal_prep: str,
    tips: str,
    subs: str,
    meta: str = "سهل · اقتصادية · نشط — حسب البطاقة · إجمالي حسب البطاقة",
    related: str = "",
    note: str = "",
) -> tuple[str, dict]:
    table, tot = worksheet(ingredients)
    tags_line = " · ".join(f"`{t}`" for t in tags)
    body = f"""# {rid} — {title_ar}

**معرّف الوصفة:** `{rid}`  
**الاسم الإنجليزي:** {title_en}  
**التصنيف:** {category} · **الحصص:** 1

> **Hero:** [PLACEHOLDER]

## البيانات الوصفية
{meta}

## الوسوم الرسمية
{tags_line}

## المعدات
{equipment}

## المكونات (غرام · معرّفات القاموس)
{ingredients_table(ingredients)}

## التعليمات
{instructions}

## التغذية (محسوبة من القاموس)
{table}

{per_serving_line(tot)}  
{('**ملاحظة:** ' + note + '  ') if note else ''}**المصدر:** dictionary/MASTER.md

## التخزين
{storage}

## إعادة التسخين
{reheat}

## تجهيز مسبق
{meal_prep}

## نصائح الشيف
{tips}

## البدائل
{subs}
"""
    if related:
        body += f"\n## وصفات ذات صلة\n{related}\n"
    return body.strip() + "\n", tot


# --- Recipe definitions -----------------------------------------------------

SNK: dict[str, dict] = {}
WRP: dict[str, dict] = {}
SOP: dict[str, dict] = {}


def snk(n, **kw):
    SNK[n] = kw


def wrp(n, **kw):
    WRP[n] = kw


def sop(n, **kw):
    SOP[n] = kw


snk(
    1,
    title_ar="زبادي يوناني بتوت موزون",
    title_en="Greek Yogurt with Portioned Berries",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Office Friendly", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("DY001", 150), ("FR004", 80), ("SP005", 1)],
    instructions="1. وزّن الزبادي.\n2. أضف التوت والقرفة.\n3. كل فورًا أو غلّف مبرّدًا ≤ 6 ساعات.",
    storage="مبرّد حتى الموعد ≤ 6 ساعات؛ الأفضل فورًا.",
    reheat="لا — سناك بارد.",
    meal_prep="وزّن في علب صباحًا.",
    tips="نكهة: ليمون مبشور. اقتصادي: توت مجمد. رفع: زبادي 180 غ. خفض: توت 50 غ.",
    subs="زبادي ↔ DY011 skyr بنفس الوزن. توت ↔ FR003 فراولة بنفس الوزن.",
    related="`BRK-001` · `SNK-009`",
    file="r-001-greek-yogurt-berries.md",
)

snk(
    2,
    title_ar="جبن قريش وخيار",
    title_en="Cottage Cheese with Cucumber",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Office Friendly", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("DY003", 150), ("VG006", 100), ("SP002", 1)],
    instructions="1. وزّن القريش.\n2. قطّع الخيار ورُش فلفلًا.\n3. كل فورًا.",
    storage="ثلاجة ≤ يوم واحد محكم.",
    reheat="لا.",
    meal_prep="علب قريش موزونة.",
    tips="نكهة: شبت VG028. رفع: قريش 180. خفض: 120.",
    subs="قريش ↔ DY001 زبادي 170 غ.",
    related="`SNK-011` · `SNK-012`",
    file="r-002-cottage-cucumber.md",
)

snk(
    3,
    title_ar="بيضتان مسلوقتان بملح خفيف",
    title_en="Two Soft-Boiled Eggs Light Salt",
    category="سناك",
    tags=["Snack", "High Protein", "Meal Prep", "Quick", "Budget", "Halal", "Contains Eggs"],
    equipment="قدر · ميزان",
    ingredients=[("EG003", 110), ("SP001", 1), ("SP003", 1)],
    instructions="1. اسلُق البيض ووزّن ≈110 غ (بيضتان).\n2. قشّر · ملح خفيف وبابريكا.",
    storage="ثلاجة مقشرة يومان أو بقشرها 5 أيام.",
    reheat="اختياري دافئ خفيف — أو بارد.",
    meal_prep="اسلُق دفعة أسبوعية.",
    tips="رفع بروتين: + EG002 60 غ. خفض: بيضة واحدة + بياض.",
    subs="بديل أخف: EG003 55 + EG002 90.",
    related="`SNK-004` · `SNK-028`",
    file="r-003-two-boiled-eggs.md",
)

snk(
    4,
    title_ar="بيضة + بياض علبة/مسلوق إضافي",
    title_en="Whole Egg Plus Extra Whites",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "Lower Fat Snack", "Halal", "Contains Eggs"],
    equipment="مقلاة/وعاء · ميزان",
    ingredients=[("EG001", 55), ("EG002", 100), ("SP001", 1), ("SP002", 1)],
    instructions="1. اخفق أو سخن البياض مع البيضة.\n2. تبّل خفيفًا بلا زيت غزير.",
    storage="يُؤكل فورًا بعد الطبخ.",
    reheat="لا يُفضَّل — حضّر عند الأكل.",
    meal_prep="وزن البياض مسبقًا.",
    tips="رفع: بياض 130. خفض: بلا زيت. بلا جبن غير موزون.",
    subs="مسلوق: EG003 55 + EG002 100.",
    related="`SNK-003` · `WRP-006`",
    file="r-004-egg-plus-whites.md",
)

snk(
    5,
    title_ar="تونة مصفاة بليمون (سناك علبة)",
    title_en="Drained Tuna Lemon Snack",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Pantry Meal", "Office Friendly", "Halal"],
    equipment="شوكة · ميزان",
    ingredients=[("FH003", 100), ("FR005", 8), ("SP002", 1)],
    instructions="1. صفِّ التونة تمامًا.\n2. ليمون وفلفل · كل بالوزن.",
    storage="فور فتح العلبة — لا تخزّن مخلوطًا طويلًا.",
    reheat="لا.",
    meal_prep="علب جاهزة في الدرج.",
    tips="نكهة: شطة SP008. رفع: 120 غ. بديل: FH004.",
    subs="+ DY001 50 غ لقوام أطرى (`SNK-006`).",
    related="`SNK-006` · `SNK-030`",
    file="r-005-tuna-lemon-snack.md",
)

snk(
    6,
    title_ar="تونة بزبادي يوناني",
    title_en="Tuna Mixed with Greek Yogurt",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("FH003", 100), ("DY001", 80), ("FR005", 5), ("SP002", 1), ("VG028", 3)],
    instructions="1. صفِّ التونة.\n2. اخلط مع الزبادي والليمون والشبت.",
    storage="فورًا أو ≤ 6 ساعات مبرّد.",
    reheat="لا.",
    meal_prep="علب تونة؛ اخلط عند الأكل.",
    tips="شطة اختيارية. رفع تونة 120. خفض زبادي 60. بلا مايونيز.",
    subs="قريش DY003 80 بدل الزبادي.",
    related="`SNK-005` · `BRK-030`",
    file="r-006-tuna-yogurt.md",
)

snk(
    7,
    title_ar="تفاح مع زبدة فول سوداني موزونة",
    title_en="Apple with Portioned Peanut Butter",
    category="سناك",
    tags=["Snack", "Quick", "No Cook", "Halal", "Contains Nuts"],
    equipment="ميزان · سكين",
    ingredients=[("FR001", 150), ("NT002", 15), ("SP005", 1)],
    instructions="1. قطّع التفاح.\n2. وزّن زبدة الفول — لا ملعقة حرة من البرطمان.",
    storage="قطّع عند الأكل.",
    reheat="لا.",
    meal_prep="عبوة زبدة موزونة مسبقًا.",
    tips="رفع بروتين: + DY001 100. خفض: زبدة 10 غ.",
    subs="زبدة لوز بنفس الوزن · إجاص 150 غ.",
    related="`SNK-008` · `BRK-021`",
    file="r-007-apple-peanut-butter.md",
)

snk(
    8,
    title_ar="تفاح مع زبادي يوناني",
    title_en="Apple with Greek Yogurt",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("FR001", 120), ("DY001", 120), ("SP005", 1), ("SA005", 5)],
    instructions="1. قطّع التفاح.\n2. اخلط أو غطّس في الزبادي مع قرفة وعسل موزون.",
    storage="≤ 6 ساعات مبرّد.",
    reheat="لا.",
    meal_prep="نعم — العسل يُوزَن مع الزبادي.",
    tips="بلا عسل يوم العجز. رفع زبادي 150. خفض عسل 0.",
    subs="توت FR004 100 بدل التفاح. إجاص بنفس الوزن.",
    related="`SNK-001` · `SNK-007`",
    file="r-008-apple-yogurt.md",
)

snk(
    9,
    title_ar="زبادي بعسل ولوز موزونين",
    title_en="Yogurt with Honey and Almonds",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Halal", "Contains Dairy", "Contains Nuts"],
    equipment="وعاء · ميزان",
    ingredients=[("DY001", 150), ("SA005", 8), ("NT001", 12), ("SP005", 1)],
    instructions="1. وزّن الزبادي.\n2. وزّن العسل واللوز — لا حفنة.",
    storage="فورًا أفضل؛ اللوز يُضاف قبل الأكل.",
    reheat="لا.",
    meal_prep="نعم بدون اللوز.",
    tips="رفع زبادي 180. خفض لوز 8. اقتصادي: عسل 5.",
    subs="DY011 skyr · فستق NT003 12.",
    related="`BRK-009` · `SNK-001`",
    file="r-009-yogurt-honey-almond.md",
)

snk(
    10,
    title_ar="جزر وحمص موزون",
    title_en="Carrot Sticks with Portioned Hummus",
    category="سناك",
    tags=["Snack", "Quick", "No Cook", "High Fiber", "Vegetarian", "Halal"],
    equipment="وعاء · ميزان",
    ingredients=[("VG010", 120), ("LG001", 80), ("FR005", 5), ("SP004", 1)],
    instructions="1. قطّع الجزر أصابع.\n2. وزّن الحمص المهروس مع ليمون وكمون — بلا زيت حر.",
    storage="الحمص يومان مبرّد.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="حمص منزلي بلا زيت زائد. رفع: + DY001 100. خفض حمص 60.",
    subs="خيار VG006 120 · فاصوليا بيضاء LG005 80 مهروسة.",
    related="`SNK-011` · `SNK-023`",
    file="r-010-carrot-hummus.md",
)

snk(
    11,
    title_ar="خيار بقريش كغانش",
    title_en="Cucumber Boats with Cottage Dip",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Office Friendly", "Halal", "Contains Dairy"],
    equipment="سكين · ميزان",
    ingredients=[("VG006", 150), ("DY003", 120), ("VG028", 2), ("FR005", 3)],
    instructions="1. فرّغ/شحّط الخيار.\n2. املأ بالقريش المتبل بالشبت والليمون.",
    storage="≤ 6 ساعات؛ القريش متبّل جاهز.",
    reheat="لا.",
    meal_prep="القريش متبّل في علبة.",
    tips="ثوم باودر SP006. رفع قريش 150. خفض 100.",
    subs="زبادي مصفى DY001 100 · فلفل VG003 أصابع بدل الخيار.",
    related="`SNK-002` · `SNK-010`",
    file="r-011-cucumber-cottage-dip.md",
)

snk(
    12,
    title_ar="علبة سناك مكتب: قريش + بيضة",
    title_en="Office Box: Cottage and Egg",
    category="سناك",
    tags=["Snack", "High Protein", "Meal Prep", "Office Friendly", "Halal", "Contains Dairy", "Contains Eggs"],
    equipment="علبة · ميزان",
    ingredients=[("DY003", 100), ("EG003", 55), ("VG006", 80), ("SP002", 1)],
    instructions="1. وزّن القريش والبيض والخيار في علبة.\n2. فلفل خفيف · كل باردًا.",
    storage="ثلاجة حتى الغداء.",
    reheat="لا.",
    meal_prep="علّب من المساء.",
    tips="بابريكا على البيض. رفع قريش 130. خفض 80.",
    subs="تونة FH003 60 بدل البيض · زبادي 120 بدل القريش.",
    related="`SNK-002` · `SNK-003`",
    file="r-012-cottage-egg-office-box.md",
)

snk(
    13,
    title_ar="بروتين شيك سناك سريع (حليب + مسحوق)",
    title_en="Quick Protein Shake Snack",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "Protein Drink Adjacent", "Halal", "Contains Dairy"],
    equipment="شيكير · ميزان",
    ingredients=[("WH001", 28), ("DY004", 250), ("IC001", 50)],
    instructions="1. وزن المسحوق حسب ملصق «حصة» (هنا 28 غ عزل).\n2. أضف الحليب والثلج · رجّ.",
    storage="يشرب فورًا.",
    reheat="لا.",
    meal_prep="أكياس مسحوق موزونة للمكتب.",
    tips="قرفة. خفض: ماء WT001 بدل جزء من الحليب. أعد الحساب بملصقك.",
    subs="انظر فئة `PRD`. ماء + DY001 100 إن لزم.",
    related="`PRD` · `BRK-024`",
    note="WH001 قيم صنف عزلة — استبدل بملصق علامتك قبل PDF.",
    file="r-013-protein-shake-snack.md",
)

snk(
    14,
    title_ar="جبنة قليلة الدسم مع طماطم",
    title_en="Light Cheese with Tomato",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "No Cook", "Halal", "Contains Dairy"],
    equipment="ميزان · سكين",
    ingredients=[("DY003", 80), ("VG005", 120), ("SP002", 1), ("OL001", 2)],
    instructions="1. وزّن الجبن/القريش.\n2. قطّع الطماطم · زيت اختياري موزون.",
    storage="≤ يوم مبرّد.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="زعتر SP009. رفع جبن 100. خفض: بلا زيت.",
    subs="قريش 120 بدل قراءة جبن أبيض محلي — تحقق بروتين/100غ.",
    related="`SNK-002` · `SNK-025`",
    file="r-014-light-cheese-tomato.md",
)

snk(
    15,
    title_ar="إداماميه مسلوق مملح خفيف",
    title_en="Light Salted Edamame Snack",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "Fiber Boost", "Vegetarian", "Halal"],
    equipment="قدر/مايكرو · ميزان",
    ingredients=[("LG006", 120), ("SP001", 1), ("SP008", 1)],
    instructions="1. اغلي/مايكرو حسب العبوة.\n2. صفي · ملح خفيف · كل بالوزن المقشر.",
    storage="مبرّد يومان.",
    reheat="مايكرو قصير.",
    meal_prep="نعم مجمد.",
    tips="الوزن للمقشر. رفع 150. خفض ملح.",
    subs="حمص LG001 100 إن تعذّر (حساب مختلف).",
    related="`SNK-010` · `SNK-023`",
    file="r-015-edamame-snack.md",
)

snk(
    16,
    title_ar="لبنة خفيفة على خيار",
    title_en="Light Labneh on Cucumber",
    category="سناك",
    tags=["Snack", "Quick", "No Cook", "Halal", "Contains Dairy"],
    equipment="ميزان · صحن",
    ingredients=[("DY010", 60), ("VG006", 150), ("SP009", 2), ("OL001", 3)],
    instructions="1. وزّن اللابنة.\n2. رتّب على الخيار · زيت موزون لا حر.",
    storage="≤ يوم.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="اقرأ دسم اللابنة. رفع: + بيض. خفض زيت 0.",
    subs="زبادي مصفى DY001 80 · اقتصادي: مصفى منزلي.",
    related="`SNK-002` · `SNK-011`",
    file="r-016-labneh-cucumber.md",
)

snk(
    17,
    title_ar="چيا بودينغ سناك صغير",
    title_en="Small Chia Pudding Snack",
    category="سناك",
    tags=["Snack", "High Protein", "Meal Prep", "High Fiber", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("SD001", 15), ("DY004", 120), ("DY001", 80), ("FR004", 40)],
    instructions="1. اخلط الشيا والحليب والزبادي.\n2. برّد ≥ 2 ساعة · زيّن بالتوت.",
    storage="ثلاجة 2–3 أيام.",
    reheat="لا.",
    meal_prep="ممتاز — دفعة ليلًا.",
    tips="فانيليا SA007 بلا سكر. رفع زبادي 100. خفض شيا 12. بلا عسل حر.",
    subs="ماء + WH001 10 غ إن لزم الملصق.",
    related="`BRK-017` · `SNK-001`",
    file="r-017-chia-pudding-snack.md",
)

snk(
    18,
    title_ar="فشار الهواء بزيت موزون",
    title_en="Air Popcorn with Portioned Oil",
    category="سناك",
    tags=["Snack", "Quick", "Air Fryer", "Vegetarian", "Halal"],
    equipment="قدر فشار / آلة · ميزان",
    ingredients=[("RI011", 30), ("OL001", 5), ("SP001", 1), ("SP003", 1)],
    instructions="1. وزّن الذرة والزيت.\n2. فرّقع · ملح وبهارات خفيفة — بلا أكياس نكهات سكرية.",
    storage="نفس اليوم مقرمشًا.",
    reheat="لا يُفضَّل.",
    meal_prep="وزّن أكياس ذرة مسبقة.",
    tips="سناك كارب. خفض زيت 3.",
    subs="بلا زيت إن سمحت الآلة (أعد الحساب).",
    related="`SNK-019`",
    file="r-018-air-popcorn.md",
)

snk(
    19,
    title_ar="لوز موزون (حفنة محسوبة)",
    title_en="Portioned Almonds",
    category="سناك",
    tags=["Snack", "No Cook", "Quick", "Halal", "Contains Nuts"],
    equipment="ميزان",
    ingredients=[("NT001", 30)],
    instructions="1. وزّن 30 غ لوز — ليست حفنة من الكيس.",
    storage="أكياس صغيرة محكمة جافة.",
    reheat="لا.",
    meal_prep="وزّن أسبوعيًا.",
    tips="اجمع مع زبادي لرفع بروتين. خفض 20 غ.",
    subs="فستق NT003 30.",
    related="`SNK-009` · `SNK-007`",
    file="r-019-portioned-almonds.md",
)

snk(
    20,
    title_ar="زبادي سادة مع كاكاو وعسل خفيف",
    title_en="Yogurt with Cocoa and Light Honey",
    category="سناك",
    tags=["Snack", "High Protein", "No Cook", "Quick", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("DY001", 150), ("SA006", 5), ("SA005", 8)],
    instructions="1. اخلط الزبادي مع الكاكاو المر.\n2. وزّن العسل — لا صب حر.",
    storage="فورًا.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="رفع زبادي 180. خفض عسل 5.",
    subs="كاكاو ↔ قرفة فقط لسعرات أقل.",
    related="`SNK-001` · `SNK-009`",
    file="r-020-yogurt-cocoa-honey.md",
)

snk(
    21,
    title_ar="صدر دجاج بقايا سناك بارد",
    title_en="Leftover Chicken Cold Snack",
    category="سناك",
    tags=["Snack", "High Protein", "Leftover", "Quick", "Halal", "No Cook"],
    equipment="ميزان",
    ingredients=[("CH002", 120), ("SA002", 20), ("VG006", 60)],
    instructions="1. وزّن شرائح الدجاج المطبوخ.\n2. خردل أو زبادي غمس · خيار.",
    storage="دجاج 3 أيام مبرّد.",
    reheat="اختياري فاتراً — أو بارد.",
    meal_prep="من بقايا التجهيز.",
    tips="رفع 150. خفض 100. بلا صوص سكري.",
    subs="رومي TK003 · تونة FH003 100 · زبادي DY001 20 بدل الخردل.",
    related="`SNK-027` · `GRL`",
    file="r-021-leftover-chicken-slices.md",
)

snk(
    22,
    title_ar="جريك زبادي مع گرانولا موزونة",
    title_en="Greek Yogurt with Portioned Granola",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("DY001", 140), ("RI015", 25), ("FR004", 40)],
    instructions="1. وزّن الجرانولا فوق الزبادي — ليست حفنة.\n2. أضف التوت.",
    storage="فورًا (الجرانولا تلين).",
    reheat="لا.",
    meal_prep="وزّن الجرانولا في أكياس.",
    tips="اقرأ سكر الجرانولا. رفع زبادي 170. خفض جرانولا 15.",
    subs="شوفان RI005 20 + قرفة بدل جرانولا سكرية.",
    related="`SNK-001` · `BRK-001`",
    note="RI015 صنف منخفضة السكر — استبدل بملصق علامتك إن اختلف.",
    file="r-022-yogurt-granola-portion.md",
)

snk(
    23,
    title_ar="حمص وطماطم كرزية",
    title_en="Chickpeas with Cherry Tomatoes",
    category="سناك",
    tags=["Snack", "No Cook", "Quick", "Vegetarian", "High Fiber", "Halal"],
    equipment="وعاء · ميزان",
    ingredients=[("LG001", 90), ("VG021", 100), ("FR005", 5), ("OL001", 3), ("SP001", 1)],
    instructions="1. صفِّ الحمص.\n2. اخلط بلطف مع الطماطم والليمون والزيت الموزون.",
    storage="يومان مبرّد.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="رفع: + DY001 80. خفض زيت 0.",
    subs="فاصوليا LG005 90.",
    related="`SNK-010`",
    file="r-023-chickpea-tomato.md",
)

snk(
    24,
    title_ar="سموذي سناك صغير (زبادي وموز مجمد)",
    title_en="Small Yogurt Banana Smoothie Snack",
    category="سناك",
    tags=["Snack", "High Protein", "Quick", "Halal", "Contains Dairy"],
    equipment="خلاط · ميزان",
    ingredients=[("DY001", 120), ("FR002", 80), ("DY004", 100), ("SD001", 5)],
    instructions="1. اخلط حتى ناعم.\n2. اشرب فورًا — سناك لا وجبة كاملة.",
    storage="فورًا.",
    reheat="لا.",
    meal_prep="جمّد شرائح موز.",
    tips="+ WH001 15 حسب الملصق. خفض موز 60. بلا عسل.",
    subs="توت FR004 80 بدل الموز.",
    related="`SNK-013` · `SNK-001`",
    file="r-024-small-yogurt-banana-smoothie.md",
)

snk(
    25,
    title_ar="جبنة فيتا قليلة مع بطيخ/شمام",
    title_en="Feta with Melon Seasonal Snack",
    category="سناك",
    tags=["Snack", "No Cook", "Quick", "Halal", "Contains Dairy"],
    equipment="ميزان · سكين",
    ingredients=[("FR008", 150), ("DY006", 40), ("VG029", 2)],
    instructions="1. وزّن البطيخ/الشمام.\n2. فيتا موزونة + نعناع — راقب الملح.",
    storage="نفس اليوم.",
    reheat="لا.",
    meal_prep="قطّع الفاكهة عند الأكل.",
    tips="لا ترفع الفيتا — ارفع بالقريش. خفض فيتا 30.",
    subs="شمام FR010 150 · قريش DY003 80 أعلى بروتينًا.",
    related="`SNK-014`",
    file="r-025-feta-melon.md",
)

snk(
    26,
    title_ar="رايس كيك مع قريش",
    title_en="Rice Cakes with Cottage Cheese",
    category="سناك",
    tags=["Snack", "Quick", "Emergency-friendly", "Halal", "Contains Dairy"],
    equipment="ميزان",
    ingredients=[("RI014", 20), ("DY003", 100), ("VG005", 40), ("SP002", 1)],
    instructions="1. وزّع القريش على الأقراص.\n2. طماطم · اقرأ ملصق الرايس كيك.",
    storage="ركّب عند الأكل.",
    reheat="لا.",
    meal_prep="قريش معلّب.",
    tips="رفع قريش 120. خفض قرص واحد (10 غ).",
    subs="خبز RI010 30 غ بدل الأقراص.",
    related="`SNK-030` · `SNK-002`",
    note="RI014 قيم صنف — طابق ملصق العلبة.",
    file="r-026-ricecake-cottage.md",
)

snk(
    27,
    title_ar="شرائح دجاج زعتر باردة",
    title_en="Cold Zaatar Chicken Slices",
    category="سناك",
    tags=["Snack", "High Protein", "Meal Prep", "Quick", "Halal"],
    equipment="ميزان",
    ingredients=[("CH002", 110), ("SP009", 3), ("VG006", 80), ("DY001", 30)],
    instructions="1. وزّن دجاجًا متبّل زعتر مطبوخًا.\n2. غمس زبادي · خيار — بلا خبز حر.",
    storage="3 أيام مبرّد.",
    reheat="فاتر اختياري.",
    meal_prep="من شواء أسبوعي.",
    tips="رفع دجاج 130. بلا خبز السناك.",
    subs="رومي TK003.",
    related="`SNK-021`",
    file="r-027-zaatar-chicken-snack.md",
)

snk(
    28,
    title_ar="بيض محشي خفيف (صفار نصف + قريش)",
    title_en="Light Deviled Eggs with Cottage",
    category="سناك",
    tags=["Snack", "High Protein", "Meal Prep", "Halal", "Contains Eggs", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("EG002", 70), ("EG004", 15), ("DY003", 60), ("SA002", 5), ("VG028", 2), ("SP003", 1)],
    instructions="1. اسلُق بيضتين (≈110 غ) · استخدم البياض كاملًا ≈70 غ وصفارًا موزونًا 15 غ فقط.\n2. اخلط الصفار مع القريش والخردل.\n3. احشِ البياض · بابريكا.",
    storage="ثلاجة يومان محكم.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="يمكن بياض فقط + قريش بلا صفار. رفع قريش 80. خفض صفار 0.",
    subs="بلا صفار: EG002 70 + DY003 80.",
    related="`SNK-003` · `SNK-004`",
    file="r-028-light-deviled-eggs.md",
)

snk(
    29,
    title_ar="زبادي بروتين عالي (سكير/يوناني) سادة فقط",
    title_en="Plain High-Protein Yogurt or Skyr",
    category="سناك",
    tags=["Snack", "High Protein", "No Cook", "Quick", "Halal", "Contains Dairy"],
    equipment="وعاء · ميزان",
    ingredients=[("DY011", 200), ("SP005", 1)],
    instructions="1. وزّن 200 غ skyr/يوناني سادة.\n2. تحقق بروتين/100غ من الملصق (≥10غ مثالي لـ skyr).",
    storage="ثلاجة حتى الموعد.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="قرفة أو ليمون. بلا نكهات سكرية جاهزة.",
    subs="DY001 200 · قريش DY003 150.",
    related="`SNK-001`",
    file="r-029-plain-high-protein-yogurt.md",
)

snk(
    30,
    title_ar="سناك طوارئ درج: تونة + رايس كيك",
    title_en="Emergency Desk: Tuna and Rice Cakes",
    category="سناك",
    tags=["Snack", "Emergency Meal", "Quick", "Pantry", "Halal"],
    equipment="شوكة · ميزان",
    ingredients=[("FH003", 100), ("RI014", 20), ("FR005", 3), ("SP002", 1)],
    instructions="1. صفِّ التونة.\n2. وزّع على الأقراص أو كل التونة ثم الأقراص.",
    storage="بعد الفتح فورًا.",
    reheat="لا.",
    meal_prep="مكونات درج طوارئ.",
    tips="رفع تونة 120. سجّل كطوارئ لا يومي.",
    subs="بلا أقراص إن توفر زبادي (`SNK-006`).",
    related="`SNK-005` · `SNK-026`",
    file="r-030-emergency-tuna-ricecake.md",
)

# --- Wraps ------------------------------------------------------------------

wrp(
    1,
    title_ar="لفة صدر دجاج وخس وزبادي",
    title_en="Chicken Lettuce Yogurt Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Office Friendly", "Quick", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة إن لزم · ميزان",
    ingredients=[
        ("RI009", 42),
        ("CH002", 140),
        ("VG007", 40),
        ("VG005", 50),
        ("VG006", 40),
        ("DY001", 40),
        ("SA002", 5),
        ("SP003", 2),
    ],
    instructions="1. سخّن التورتيلا ثوانٍ إن جفّت.\n2. وزّع الصوص ثم الدجاج والخضار.\n3. لفّ بإحكام.",
    storage="الحشوة منفصلة حتى 2 يوم · لفّ عند الأكل.",
    reheat="الدجاج فقط.",
    meal_prep="نعم للحشوة.",
    tips="بابريكا. رفع دجاج 160. خفض تورتيلا ≤35 غ إن وُجدت. بلا جبنة دسمة.",
    subs="خس كبير بدل التورتيلا يوم الكارب المنخفض (`WRP-008`). رومي TK003.",
    related="`LUN-014` · `DIN-016` · `WRP-008`",
    file="r-001-chicken-lettuce-yogurt-wrap.md",
)

wrp(
    2,
    title_ar="لفة تونة وخيار",
    title_en="Tuna Cucumber Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Quick", "No-cook fill", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="ميزان",
    ingredients=[
        ("RI009", 42),
        ("FH003", 120),
        ("DY001", 40),
        ("VG006", 60),
        ("VG007", 30),
        ("FR005", 5),
        ("SP002", 1),
    ],
    instructions="1. اخلط التونة والزبادي.\n2. لفّ مع الخضار.",
    storage="الحشوة ≤ يوم · لفّ لاحقًا.",
    reheat="لا.",
    meal_prep="نعم للحشوة.",
    tips="رفع تونة 140. بلا مايونيز.",
    subs="سلمون معلب FH004.",
    related="`WRP-020` · `SNK-006`",
    file="r-002-tuna-cucumber-wrap.md",
)

wrp(
    3,
    title_ar="لفة رومي وخردل",
    title_en="Turkey Mustard Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Quick", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="ميزان",
    ingredients=[
        ("RI009", 42),
        ("TK003", 120),
        ("VG007", 40),
        ("VG005", 50),
        ("DY001", 30),
        ("SA002", 10),
    ],
    instructions="1. وزّع الصوص.\n2. رومي · خضار · لفّ.",
    storage="يومان للحشوة الجافة.",
    reheat="لا — بارد.",
    meal_prep="نعم.",
    tips="اقرأ سكر الرومي المدخن. رفع 140. جبنة = صفر.",
    subs="دجاج CH002.",
    related="`WRP-017`",
    file="r-003-turkey-mustard-wrap.md",
)

wrp(
    4,
    title_ar="لفة شاورما دجاج خفيفة",
    title_en="Light Chicken Shawarma Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy", "Meal Prep"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 45),
        ("CH002", 140),
        ("VG007", 30),
        ("VG005", 50),
        ("VG004", 20),
        ("DY001", 50),
        ("VG015", 3),
        ("SP004", 2),
        ("SP003", 2),
        ("OL001", 5),
    ],
    instructions="1. سخّن الدجاج المتبّل (يشمل الزيت المحسوب).\n2. صوص زبادي ثوم.\n3. لفّ مع الخضار.",
    storage="دجاج 3 أيام.",
    reheat="سخّن الدجاج.",
    meal_prep="تتبيل مسبق.",
    tips="انظر `LUN-006` وعاء بلا خبز. رفع دجاج 160.",
    subs="وعاء بدون تورتيلا.",
    related="`LUN-006` · `WRP-001`",
    meta="متوسط · متوسطة · نشط 15 · إجمالي 25",
    file="r-004-light-shawarma-wrap.md",
)

wrp(
    5,
    title_ar="لفة فاهيتا دجاج",
    title_en="Chicken Fajita Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Quick", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("CH001", 140),
        ("VG003", 70),
        ("VG004", 50),
        ("OL001", 6),
        ("SP003", 2),
        ("SP004", 2),
        ("SP008", 1),
        ("DY001", 40),
        ("VG007", 20),
    ],
    instructions="1. اقلي الدجاج والخضار بالبهارات والزيت.\n2. لفّ مع زبادي.",
    storage="الحشوة يومان.",
    reheat="مقلاة/مايكرو للحشوة.",
    meal_prep="نعم.",
    tips="بلا شيدر. رفع دجاج 160. خفض زيت 4.",
    subs="`DIN-016` على خس.",
    related="`DIN-016` · `WRP-019`",
    file="r-005-chicken-fajita-wrap.md",
)

wrp(
    6,
    title_ar="لفة بيض وخضار",
    title_en="Egg Veggie Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Quick", "Halal", "Contains Eggs", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("EG001", 110),
        ("EG002", 60),
        ("VG008", 50),
        ("VG009", 40),
        ("OL001", 5),
        ("DY003", 15),
        ("SP002", 1),
        ("SP003", 1),
    ],
    instructions="1. اطبخ البيض والخضار بالزيت.\n2. لفّ في التورتيلا مع جبن قليل موزون.",
    storage="يُفضل فورًا.",
    reheat="مايكرو قصير إن لزم.",
    meal_prep="خضار مقطعة مسبقًا.",
    tips="رفع بياض 90. خفض جبن 0.",
    subs="قريش 40 بدل الجبن.",
    related="`WRP-017` · `BRK`",
    file="r-006-egg-veggie-wrap.md",
)

wrp(
    7,
    title_ar="لفة قريش وخضار متوسطية",
    title_en="Mediterranean Cottage Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "No-cook", "Quick", "Vegetarian", "Halal", "Contains Dairy", "Contains Gluten"],
    equipment="ميزان",
    ingredients=[
        ("RI009", 42),
        ("DY003", 150),
        ("VG006", 50),
        ("VG005", 50),
        ("VG030", 10),
        ("SP009", 2),
        ("SP002", 1),
    ],
    instructions="1. وزّع القريش.\n2. خضار · زيتون موزون · لفّ.",
    storage="≤ يوم مركّب · أفضل فصل المكوّنات.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="رفع قريش 180. خفض زيتون 5. + دجاج 60 إن احتجت.",
    subs="لبنة DY010 80 + زبادي.",
    related="`WRP-001`",
    file="r-007-cottage-mediterranean-wrap.md",
)

wrp(
    8,
    title_ar="لفة خس فقط (بلا تورتيلا) بدجاج",
    title_en="Lettuce-Only Chicken Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Lower Carb", "Quick", "Halal", "Contains Dairy", "No Cook"],
    equipment="ميزان",
    ingredients=[("VG007", 80), ("CH002", 150), ("VG005", 40), ("DY001", 40), ("SA002", 5)],
    instructions="1. افرد أوراق خس كبيرة.\n2. حشوة دجاج وزبادي وخردل وطماطم · لفّ.",
    storage="الحشوة يومان · الخس عند الأكل.",
    reheat="الدجاج فقط.",
    meal_prep="نعم للحشوة.",
    tips="رفع دجاج 170. أضف تورتيلا فقط إن حسبتها.",
    subs="رومي TK003.",
    related="`WRP-001`",
    file="r-008-lettuce-chicken-wrap.md",
)

wrp(
    9,
    title_ar="لفة لحم بقري رفيع وخضار",
    title_en="Lean Beef Veggie Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("BF002", 130),
        ("VG003", 60),
        ("VG004", 40),
        ("OL001", 6),
        ("DY001", 40),
        ("SP003", 2),
        ("SP002", 1),
        ("VG007", 20),
    ],
    instructions="1. اشوِ شرائح اللحم مع الخضار والزيت.\n2. لفّ مع زبادي.",
    storage="يومان.",
    reheat="مقلاة.",
    meal_prep="نعم.",
    tips="رفع لحم 150. خفض زيت 4.",
    subs="دجاج أوفر.",
    related="`WRP-015`",
    meta="متوسط · متوسطة · نشط 15 · إجمالي 25",
    file="r-009-beef-veggie-wrap.md",
)

wrp(
    10,
    title_ar="لفة جمبري حارة خفيفة",
    title_en="Light Spicy Shrimp Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Quick", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("SH001", 140),
        ("VG012", 60),
        ("VG010", 30),
        ("DY001", 40),
        ("SP008", 1),
        ("SP003", 1),
        ("OL001", 6),
        ("FR005", 8),
    ],
    instructions="1. اقلي الجمبري بالبهارات والزيت.\n2. اخلط كولسلو خفيف بالزبادي · لفّ.",
    storage="يوم للجمبري المطبوخ.",
    reheat="خفيف فقط — لا تُبالغ.",
    meal_prep="الكرنب مبروش.",
    tips="رفع 160. خفض زيت 4. بلا مايونيز.",
    subs="سمك أبيض FH001.",
    related="`WRP-019`",
    file="r-010-spicy-shrimp-wrap.md",
)

wrp(
    11,
    title_ar="لفة دجاج بيستو خفيف",
    title_en="Light Pesto Chicken Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy", "Contains Nuts"],
    equipment="ميزان · مقلاة إن لزم",
    ingredients=[
        ("RI009", 42),
        ("CH002", 140),
        ("VG005", 50),
        ("VG007", 30),
        ("VG022", 8.6),
        ("OL001", 5.4),
        ("NT001", 2.2),
        ("DY007", 1.7),
        ("VG015", 0.9),
        ("FR005", 1.1),
        ("SP001", 0.2),
    ],
    instructions="1. وزّع بيستو منزلي موزون (مكوّنات ضمن ~20 غ).\n2. دجاج · خضار · لفّ.",
    storage="بيستو مجمّد مكعبات · دجاج منفصل.",
    reheat="الدجاج يُسخَّن.",
    meal_prep="نعم.",
    tips="انظر `LUN-022` و`SAUCE-004`. خفض بيستو 15 غ إجمالي. رفع دجاج 160.",
    subs="زبادي ثوم أقل دهنًا.",
    related="`LUN-022` · `DIN-027` · `SAUCE-004`",
    note="بيستو ≈ حصة SAUCE-004 (20 غ) موسَّعة إلى معرّفات القاموس.",
    file="r-011-light-pesto-chicken-wrap.md",
)

wrp(
    12,
    title_ar="لفة حمص ودجاج",
    title_en="Hummus Chicken Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten"],
    equipment="ميزان",
    ingredients=[
        ("RI009", 42),
        ("LG001", 50),
        ("CH002", 130),
        ("VG006", 50),
        ("VG005", 40),
        ("VG022", 5),
        ("FR005", 5),
    ],
    instructions="1. ادهن الحمص المهروس الموزون.\n2. أضف الدجاج والخضار · لفّ.",
    storage="ركّب لاحقًا.",
    reheat="الدجاج فقط.",
    meal_prep="نعم.",
    tips="رفع دجاج 150. خفض حمص 40. بلا زيت إضافي في الحمص.",
    subs="زيادة دجاج بدل حمص غزير.",
    related="`WRP-001` · `EGY-022`",
    file="r-012-hummus-chicken-wrap.md",
)

wrp(
    13,
    title_ar="بوريتو لفة دجاج وفاصوليا",
    title_en="Chicken Bean Burrito Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy", "High Fiber"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 45),
        ("CH001", 130),
        ("RI001", 60),
        ("LG004", 50),
        ("VG019", 30),
        ("DY001", 40),
        ("VG007", 20),
        ("SP003", 2),
        ("SP004", 1),
        ("OL001", 5),
    ],
    instructions="1. اطبخ الدجاج بالبهارات والزيت.\n2. لفّ مع أرز وفاصوليا وذرة وزبادي وخس — تورتيلا واحدة فقط.",
    storage="مكونات منفصلة يومان.",
    reheat="الحشوة.",
    meal_prep="نعم.",
    tips="خفض أرز 40. رفع دجاج 150. إن زاد الكارب → `LUN-013` وعاء.",
    subs="فاصوليا بيضاء LG005.",
    related="`LUN-013`",
    file="r-013-chicken-bean-burrito-wrap.md",
)

wrp(
    14,
    title_ar="لفة سمك أبيض مع سلطة وخردل",
    title_en="White Fish Mustard Salad Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("FH001", 150),
        ("VG007", 40),
        ("VG006", 40),
        ("DY001", 35),
        ("SA002", 8),
        ("FR005", 5),
    ],
    instructions="1. اطبخ/اشوِ السمك وفتّته.\n2. اخلط صوص زبادي-خردل · لفّ.",
    storage="سمك يوم الطبخ أفضل.",
    reheat="خفيف.",
    meal_prep="الصوص مسبقًا.",
    tips="رفع 170. بلا طحين مقلي.",
    subs="تونة FH003.",
    related="`WRP-002`",
    file="r-014-white-fish-wrap.md",
)

wrp(
    15,
    title_ar="لفة كفتة فرن خفيفة مع سلطة",
    title_en="Oven Kofta Salad Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="فرن · ميزان",
    ingredients=[
        ("RI009", 42),
        ("TK002", 130),
        ("VG007", 40),
        ("VG005", 25),
        ("VG004", 15),
        ("DY001", 45),
        ("SP003", 1),
        ("OL001", 5),
    ],
    instructions="1. شكّل كفتة رومي مع الزيت واشوِها.\n2. لفّ مع السلطة والزبادي.",
    storage="3 أيام كفتة.",
    reheat="فرن/مايكرو.",
    meal_prep="جمّد أسياخ نيئة.",
    tips="رومي أقل دهنًا من بقري. انظر `LUN-031`.",
    subs="BF001 بحذر دهون أعلى — أعد الحساب.",
    related="`LUN-031`",
    file="r-015-kofta-salad-wrap.md",
)

wrp(
    16,
    title_ar="لفة دجاج باربيكيو خفيف",
    title_en="Light BBQ Chicken Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("CH001", 140),
        ("SA009", 25),
        ("VG012", 50),
        ("DY001", 30),
        ("OL001", 4),
    ],
    instructions="1. اقلي الدجاج مع صوص باربيكيو منزلي موزون (انظر `SAUCE-005`).\n2. لفّ مع الكرنب والزبادي.",
    storage="يومان · حضّر الصوص برطمان.",
    reheat="نعم.",
    meal_prep="نعم.",
    tips="لا صوص مطاعم حر. عسل داخل صنف الصوص محدود. رفع دجاج 160.",
    subs="`LUN-039` تيرياكي أسلوب.",
    related="`LUN-039` · `WRP-005` · `SAUCE-005`",
    file="r-016-light-bbq-chicken-wrap.md",
)

wrp(
    17,
    title_ar="لفة إفطار رومي وبيض",
    title_en="Turkey Egg Breakfast Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Quick", "Halal", "Contains Eggs", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("EG001", 110),
        ("TK003", 60),
        ("VG008", 40),
        ("OL001", 4),
        ("DY003", 10),
        ("SP002", 1),
    ],
    instructions="1. اخفق البيض مع الرومي والسبانخ.\n2. لفّ مع جبن قليل.",
    storage="يُفضل فورًا.",
    reheat="قصير.",
    meal_prep="مكونات جاهزة.",
    tips="رفع بياض 60. خفض جبن 0.",
    subs="دجاج بدل الرومي.",
    related="`WRP-006`",
    file="r-017-turkey-egg-breakfast-wrap.md",
)

wrp(
    18,
    title_ar="لفة سلمون مع زبادي وشبت",
    title_en="Salmon Dill Yogurt Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "No Cook", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="ميزان",
    ingredients=[
        ("RI009", 42),
        ("FH004", 100),
        ("DY001", 50),
        ("VG006", 50),
        ("VG028", 5),
        ("FR005", 5),
        ("SP002", 1),
    ],
    instructions="1. اخلط الزبادي والشبت.\n2. رتّب السلمون المصفى والخيار · لفّ.",
    storage="≤ يوم.",
    reheat="لا.",
    meal_prep="نعم.",
    tips="مدخن: وزّن بدقة أعلى ملحًا/دسمًا.",
    subs="تونة أوفر FH003.",
    related="`LUN-034`",
    file="r-018-salmon-dill-wrap.md",
)

wrp(
    19,
    title_ar="لفة دجاج حارة كرنب",
    title_en="Spicy Chicken Slaw Wrap",
    category="لفائف",
    tags=["Wrap", "High Protein", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="مقلاة · ميزان",
    ingredients=[
        ("RI009", 42),
        ("CH001", 140),
        ("VG012", 70),
        ("DY001", 50),
        ("SP008", 2),
        ("SP003", 1),
        ("SP006", 1),
        ("OL001", 5),
        ("FR005", 5),
    ],
    instructions="1. تبّل الدجاج واطهَ بالزيت.\n2. اخلط الكولسلو بالزبادي · لفّ.",
    storage="يومان منفصل.",
    reheat="الدجاج.",
    meal_prep="نعم.",
    tips="الحار من البهارات لا الزيت. رفع دجاج 160.",
    subs="`WRP-010` جمبري.",
    related="`WRP-010`",
    file="r-019-spicy-chicken-slaw-wrap.md",
)

wrp(
    20,
    title_ar="لفة طوارئ: تونة وقريش",
    title_en="Emergency Tuna Cottage Wrap",
    category="لفائف",
    tags=["Wrap", "Emergency", "Quick", "High Protein", "Halal", "Contains Gluten", "Contains Dairy"],
    equipment="ميزان",
    ingredients=[("RI009", 40), ("FH003", 100), ("DY003", 80), ("SP002", 1), ("FR005", 3)],
    instructions="1. اخلط التونة والقريش.\n2. لفّ في تورتيلا — سجّلها طوارئ.",
    storage="فور التركيب.",
    reheat="لا.",
    meal_prep="مكونات درج.",
    tips="رفع تونة 120. لا تجعلها يومية.",
    subs="بلا تورتيلا → `SNK-006`.",
    related="`WRP-002` · `SNK-006`",
    file="r-020-emergency-tuna-cottage-wrap.md",
)

# --- Soups ------------------------------------------------------------------

sop(
    1,
    title_ar="شوربة دجاج وخضار عالية البروتين",
    title_en="High-Protein Chicken Vegetable Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Meal Prep", "Halal"],
    equipment="قدر · ميزان",
    ingredients=[
        ("CH001", 160),
        ("VG010", 60),
        ("VG002", 80),
        ("VG004", 40),
        ("VG003", 40),
        ("WT001", 400),
        ("OL001", 5),
        ("VG015", 4),
        ("VG022", 2),
        ("SP001", 1),
    ],
    instructions="1. اقلي البصل والدجاج خفيفًا بالزيت.\n2. أضف الخضار والماء · هادئ 20 د.\n3. عبّئ حصة موزونة.",
    storage="3–4 أيام مبرّد · تجميد شهرين.",
    reheat="قدر أو مايكرو.",
    meal_prep="ضاعف الكمية وقسّم.",
    tips="ليمون آخر الطبخ. رفع دجاج 190. خفض زيت 3. شعيرية RI008 15 غ جاف اختياري محسوب.",
    subs="انظر `DIN-006`.",
    related="`DIN-006` · `SOP-008`",
    file="r-001-high-protein-chicken-veg-soup.md",
)

sop(
    2,
    title_ar="شوربة عدس حمراء بدجاج",
    title_en="Red Lentil Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "High Fiber", "Halal", "Meal Prep"],
    equipment="قدر · ميزان",
    ingredients=[
        ("LG003", 40),
        ("CH002", 100),
        ("VG004", 40),
        ("VG010", 40),
        ("VG005", 60),
        ("SP004", 2),
        ("OL001", 5),
        ("WT001", 350),
        ("VG015", 4),
        ("SP001", 1),
        ("FR005", 8),
    ],
    instructions="1. اقلي البصل.\n2. أضف العدس الجاف والماء والخضار والبهارات · اطبخ حتى يلين.\n3. أضف الدجاج المطبوخ آخر 5 د · ليمون.",
    storage="3 أيام.",
    reheat="قدر — قد تحتاج ماء.",
    meal_prep="نعم.",
    tips="التزم بوزن الجاف المرجعي. رفع دجاج 130.",
    subs="عدس مطبوخ LG002 ≈110 غ بدل الجاف مع تقليل الماء.",
    related="`SOP-010`",
    file="r-002-red-lentil-chicken-soup.md",
)

sop(
    3,
    title_ar="شوربة طماطم مع كرات رومي",
    title_en="Tomato Turkey Meatball Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal", "Meal Prep"],
    equipment="قدر · فرن/مقلاة · ميزان",
    ingredients=[
        ("VG020", 250),
        ("TK002", 120),
        ("VG004", 40),
        ("VG015", 4),
        ("OL001", 6),
        ("WT001", 200),
        ("VG022", 2),
        ("SP001", 1),
        ("EG001", 15),
    ],
    instructions="1. شكّل كرات صغيرة مع البيض الرابط واشوِ 15 د.\n2. حضّر قاعدة الطماطم.\n3. أضف الكرات 10 د.",
    storage="3 أيام.",
    reheat="قدر.",
    meal_prep="جمّد الكرات.",
    tips="رفع رومي 140. بلا كريمة.",
    subs="دجاج مفروم CH004.",
    related="`SOP-009`",
    file="r-003-tomato-turkey-meatball-soup.md",
)

sop(
    4,
    title_ar="شوربة فطر ودجاج خفيفة",
    title_en="Light Mushroom Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal", "Contains Dairy"],
    equipment="قدر · ميزان",
    ingredients=[
        ("CH001", 140),
        ("VG009", 150),
        ("VG004", 40),
        ("WT001", 350),
        ("OL001", 5),
        ("VG015", 4),
        ("DY001", 50),
        ("SP002", 1),
        ("SP001", 1),
    ],
    instructions="1. اطبخ الدجاج والفطر والبصل في المرق.\n2. ارفع عن النار الشديدة · قلّب الزبادي — لا تغلي بعده.",
    storage="2–3 أيام.",
    reheat="هادئ بلا غليان بعد الزبادي.",
    meal_prep="أضف الزبادي عند التقديم.",
    tips="رفع دجاج 170. هرس جزء من الفطر.",
    subs="بلا زبادي يومًا أخف.",
    related="`SOP-007`",
    file="r-004-light-mushroom-chicken-soup.md",
)

sop(
    5,
    title_ar="شوربة سمك بيضاء خفيفة",
    title_en="Light White Fish Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal"],
    equipment="قدر · ميزان",
    ingredients=[
        ("FH001", 160),
        ("VG002", 80),
        ("VG010", 40),
        ("VG004", 30),
        ("WT001", 350),
        ("OL001", 5),
        ("VG015", 3),
        ("FR005", 10),
        ("VG022", 5),
        ("SP001", 1),
    ],
    instructions="1. اطبخ الخضار في الماء 10 د.\n2. أضف السمك 6–8 د فقط · ليمون وبقدونس.",
    storage="يوم أفضل للسمك.",
    reheat="خفيف جدًا.",
    meal_prep="الخضار مسبقًا.",
    tips="لا تقلّب بعنف. رفع سمك 190.",
    subs="شبت بدل البقدونس.",
    related="`SOP-012`",
    file="r-005-light-white-fish-soup.md",
)

sop(
    6,
    title_ar="شوربة فاصوليا بيضاء ودجاج",
    title_en="White Bean Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "High Fiber", "Halal", "Meal Prep"],
    equipment="قدر · ميزان",
    ingredients=[
        ("LG005", 120),
        ("CH001", 120),
        ("VG005", 80),
        ("VG004", 40),
        ("VG010", 40),
        ("WT001", 300),
        ("OL001", 5),
        ("VG015", 4),
        ("VG022", 2),
        ("SP001", 1),
    ],
    instructions="1. اقلي البصل والثوم والدجاج.\n2. أضف الفاصوليا والطماطم والجزر والماء · أنضج.\n3. هرس ربع الفاصوليا اختياري للقوام.",
    storage="3–4 أيام.",
    reheat="قدر.",
    meal_prep="نعم · معلب مصفى اقتصادي.",
    tips="رفع دجاج 150.",
    subs="فاصوليا سوداء LG004.",
    related="`SOP-001`",
    file="r-006-white-bean-chicken-soup.md",
)

sop(
    7,
    title_ar="شوربة بروكلي وزبادي مع دجاج",
    title_en="Broccoli Yogurt Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal", "Contains Dairy"],
    equipment="قدر · ميزان",
    ingredients=[
        ("VG001", 200),
        ("CH001", 120),
        ("VG004", 30),
        ("WT001", 300),
        ("OL001", 4),
        ("DY001", 60),
        ("VG015", 3),
        ("SP001", 1),
    ],
    instructions="1. اطبخ البروكلي والبصل والدجاج.\n2. اهرس جزءًا.\n3. أضف الزبادي بعيدًا عن الغليان.",
    storage="2–3 أيام.",
    reheat="هادئ.",
    meal_prep="أضف الزبادي عند الأكل.",
    tips="رفع دجاج 150.",
    subs="قرنبيط VG014.",
    related="`SOP-004`",
    file="r-007-broccoli-yogurt-chicken-soup.md",
)

sop(
    8,
    title_ar="حساء دجاج آسيوي خفيف",
    title_en="Light Asian-Style Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal"],
    equipment="قدر · ميزان",
    ingredients=[
        ("CH001", 160),
        ("VG012", 120),
        ("VG009", 60),
        ("WT001", 400),
        ("SA001", 12),
        ("VG015", 5),
        ("VG016", 4),
        ("VG027", 20),
        ("OL001", 3),
    ],
    instructions="1. اقلي الثوم والزنجبيل خفيفًا.\n2. أضف الماء والدجاج والخضار · صويا خفيفة.\n3. بصل أخضر آخر الطبخ.",
    storage="3 أيام.",
    reheat="قدر.",
    meal_prep="نعم.",
    tips="نودلز RI008 20 غ جاف اختياري محسوب. رفع دجاج 180. بلا رامن دسم جاهز.",
    subs="جمبري SH001.",
    related="`SOP-001`",
    file="r-008-light-asian-chicken-soup.md",
)

sop(
    9,
    title_ar="شوربة كوسة مهروسة مع رومي مفروم",
    title_en="Zucchini Puree Turkey Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal", "Contains Dairy"],
    equipment="قدر · ميزان",
    ingredients=[
        ("VG002", 250),
        ("TK002", 120),
        ("VG004", 40),
        ("WT001", 250),
        ("OL001", 5),
        ("VG015", 3),
        ("SP003", 1),
        ("SP004", 1),
        ("DY001", 30),
    ],
    instructions="1. اقلي الرومي.\n2. اطبخ الكوسة واهرِس.\n3. ادمج · زبادي على الوجه موزون.",
    storage="3 أيام.",
    reheat="هادئ.",
    meal_prep="نعم.",
    tips="رفع رومي 140. قرع بنفس الوزن تقريبًا.",
    subs="دجاج مفروم CH004.",
    related="`SOP-003`",
    file="r-009-zucchini-turkey-soup.md",
)

sop(
    10,
    title_ar="شوربة حريرة عالية البروتين خفيفة",
    title_en="High-Protein Light Harira",
    category="شوربات",
    tags=["Soup", "High Protein", "High Fiber", "Halal", "Meal Prep"],
    equipment="قدر · ميزان",
    ingredients=[
        ("CH001", 100),
        ("LG002", 80),
        ("LG001", 60),
        ("VG005", 80),
        ("VG004", 40),
        ("VG026", 20),
        ("VG023", 10),
        ("RI008", 15),
        ("WT001", 350),
        ("OL001", 5),
        ("SP004", 2),
        ("SP010", 1),
        ("SP003", 1),
        ("FR005", 10),
        ("SP001", 1),
    ],
    instructions="1. اقلي البصل والتوابل.\n2. أضف السوائل والبقول والدجاج.\n3. أضف الشعيرية آخر 5 د · ليمون وكزبرة.",
    storage="3 أيام (الشعيرية تمتص).",
    reheat="رشة ماء.",
    meal_prep="نعم.",
    tips="رفع دجاج 130. خفض شعيرية 10. بدون سمن حر.",
    subs="انظر `SAU` حريرة إن وُجدت.",
    related="`SOP-002` · `SAU-016`",
    file="r-010-high-protein-light-harira.md",
)

sop(
    11,
    title_ar="شوربة ملفوف ودجاج",
    title_en="Cabbage Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal", "Meal Prep"],
    equipment="قدر · ميزان",
    ingredients=[
        ("CH001", 150),
        ("VG012", 200),
        ("VG010", 50),
        ("VG004", 40),
        ("VG005", 80),
        ("WT001", 350),
        ("OL001", 5),
        ("SP004", 2),
        ("VG015", 3),
        ("SP001", 1),
    ],
    instructions="1. اقلي البصل والدجاج.\n2. أضف الملفوف والجزر والطماطم والماء · أنضج حتى يلين الملفوف.",
    storage="3–4 أيام.",
    reheat="قدر.",
    meal_prep="نعم — حجمية ومنخفضة الكثافة.",
    tips="رفع دجاج 180.",
    subs="كوسة بدل جزء من الملفوف.",
    related="`SOP-001`",
    file="r-011-cabbage-chicken-soup.md",
)

sop(
    12,
    title_ar="شوربة جمبري حارة خفيفة",
    title_en="Light Spicy Shrimp Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Quick", "Halal"],
    equipment="قدر · ميزان",
    ingredients=[
        ("SH001", 150),
        ("VG005", 100),
        ("VG002", 80),
        ("WT001", 350),
        ("OL001", 4),
        ("VG015", 5),
        ("SP008", 1),
        ("SP003", 1),
        ("FR005", 8),
        ("VG022", 5),
        ("SP001", 1),
    ],
    instructions="1. اقلي الثوم والشطة.\n2. أضف الماء والطماطم والكوسة.\n3. الجمبري آخر 3–4 د · ليمون وبقدونس.",
    storage="يوم للجمبري.",
    reheat="قصير جدًا.",
    meal_prep="القاعدة بدون جمبري.",
    tips="لا تُبالغ طبخ الجمبري. رفع 180.",
    subs="سمك أبيض FH001.",
    related="`SOP-005`",
    file="r-012-spicy-shrimp-soup.md",
)

sop(
    13,
    title_ar="شوربة شعيرية ودجاج موزونة",
    title_en="Portioned Noodle Chicken Soup",
    category="شوربات",
    tags=["Soup", "High Protein", "Halal", "Contains Gluten"],
    equipment="قدر · ميزان",
    ingredients=[
        ("CH001", 150),
        ("RI008", 30),
        ("VG010", 50),
        ("VG004", 40),
        ("WT001", 400),
        ("OL001", 4),
        ("VG015", 3),
        ("VG022", 2),
        ("SP001", 1),
        ("FR005", 5),
    ],
    instructions="1. اطبخ الدجاج والخضار في الماء.\n2. أضف الشعيرية الجافة 30 غ كحد أقصى حسب العبوة.",
    storage="يومان (الشعيرية تمتص).",
    reheat="رشة ماء.",
    meal_prep="نعم بدون شعيرية — أضف عند التقديم.",
    tips="رفع دجاج 180. خفض شعيرية 20. انظر `LUN-032`.",
    subs="كينوا مطبوخة RI003 80 بدل الشعيرية.",
    related="`LUN-032`",
    file="r-013-portioned-noodle-chicken-soup.md",
)

sop(
    14,
    title_ar="شوربة طماطم مع بيض مسلوق",
    title_en="Tomato Soup with Boiled Egg",
    category="شوربات",
    tags=["Soup", "High Protein", "Vegetarian Option", "Halal", "Contains Eggs"],
    equipment="قدر · ميزان",
    ingredients=[
        ("VG020", 300),
        ("VG004", 40),
        ("VG015", 4),
        ("WT001", 200),
        ("OL001", 5),
        ("EG003", 110),
        ("VG022", 2),
        ("SP001", 1),
        ("SP002", 1),
    ],
    instructions="1. حضّر الشوربة 15 د.\n2. قدّم مع البيض المقطّع فوق الوجه.",
    storage="الأساس 3 أيام · البيض يُضاف عند الأكل.",
    reheat="الأساس فقط.",
    meal_prep="نعم للقاعدة.",
    tips="بيضتان للبروتين عند غياب اللحم.",
    subs="دجاج 100 غ بدل البيض مع إعادة حساب.",
    related="`SOP-003`",
    file="r-014-tomato-egg-soup.md",
)

sop(
    15,
    title_ar="شوربة طوارئ: مرق + تونة + خضار مجمّدة",
    title_en="Emergency Tuna Frozen-Veg Soup",
    category="شوربات",
    tags=["Soup", "Emergency", "Quick", "High Protein", "Halal"],
    equipment="قدر · ميزان",
    ingredients=[
        ("FH003", 100),
        ("VG018", 150),
        ("WT001", 350),
        ("SP006", 1),
        ("SP002", 1),
        ("FR005", 5),
        ("OL001", 2),
    ],
    instructions="1. اغلي الخضار 5 د.\n2. أضف التونة للتدفئة فقط · تبّل.",
    storage="فورًا بعد التونة.",
    reheat="—",
    meal_prep="خزّن المكونات في المكتب/البيت.",
    tips="سجّل كطوارئ. بلا نودلز رامن دسمة.",
    subs="دجاج معلب محسوب إن وُجد.",
    related="`SNK-005` · `SOP-001`",
    file="r-015-emergency-tuna-veg-soup.md",
)


def write_all() -> list[tuple[str, int, int, float, float]]:
    """Return list of (id, old_kcal_placeholder, new_kcal, new_p, delta_pct) — old filled later from index."""
    results = []
    mapping = [
        ("snacks", SNK, "SNK"),
        ("wraps", WRP, "WRP"),
        ("soups", SOP, "SOP"),
    ]
    for folder, store, prefix in mapping:
        for num, data in sorted(store.items()):
            rid = f"{prefix}-{num:03d}"
            file = data["file"]
            kw = {k: v for k, v in data.items() if k != "file"}
            body, tot = card(rid=rid, **kw)
            path = RECIPES / folder / file
            path.write_text(body, encoding="utf-8")
            results.append((rid, int(round(tot["kcal"])), round(tot["p"], 1)))
            print(f"Wrote {rid} → {file} · {int(round(tot['kcal']))} kcal · P{fmt_num(tot['p'], 'p')}")
    return results


def update_index(totals: list[tuple[str, int, float]]) -> int:
    text = INDEX.read_text(encoding="utf-8")
    changed = 0
    for rid, kcal, p in totals:
        # Protein display: whole if >=10 else 1 decimal
        p_disp = fmt_num(p, "p")
        pattern = rf"(\| {re.escape(rid)} \| [^|]+ \| [^|]+ \| )(\d+)( \| )([\d.]+)( \| )"

        def repl(m, kcal=kcal, p_disp=p_disp):
            nonlocal changed
            old_k, old_p = int(m.group(2)), float(m.group(4))
            if old_k != kcal or abs(old_p - float(p_disp)) > 0.05:
                changed += 1
            return f"{m.group(1)}{kcal}{m.group(3)}{p_disp}{m.group(5)}"

        new_text, n = re.subn(pattern, repl, text, count=1)
        if n:
            text = new_text
        else:
            print(f"WARN: index row not found for {rid}")
    INDEX.write_text(text, encoding="utf-8")
    return changed


def main():
    missing = []
    for store in (SNK, WRP, SOP):
        for data in store.values():
            for iid, _g in data["ingredients"]:
                if iid not in MASTER:
                    missing.append(iid)
    if missing:
        raise SystemExit(f"Missing MASTER IDs: {sorted(set(missing))}")
    totals = write_all()
    # Re-load files written — write_all mutated dicts via pop; rebuild totals cleanly
    # totals already have kcal/p
    changed = update_index(totals)
    print(f"\nFiles written: {len(totals)}")
    print(f"Index rows updated (kcal/P differed): {changed}")
    # Print index comparison using previous values from git isn't available; print new macros
    print("\nID,kcal,P")
    for rid, kcal, p in totals:
        print(f"{rid},{kcal},{fmt_num(p, 'p')}")


if __name__ == "__main__":
    main()
