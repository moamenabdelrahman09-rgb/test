# -*- coding: utf-8 -*-
"""Write Egyptian household recipes and replace the listed legacy tuna cards."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book" / "part-04-recipes"
MASTER: dict[str, tuple[float, float, float, float, float]] = {}
NAMES: dict[str, tuple[str, str]] = {}

for line in (ROOT / "dictionary" / "MASTER.md").read_text(encoding="utf-8").splitlines():
    cells = [cell.strip() for cell in line.strip("|").split("|")]
    if line.startswith("| ") and len(cells) >= 9 and re.fullmatch(r"[A-Z]{2}\d{3}", cells[0]):
        MASTER[cells[0]] = tuple(map(float, cells[4:9]))
        NAMES[cells[0]] = (cells[1], cells[3])


def scale(rows: list[tuple[str, float]]):
    detail, totals = [], [0.0] * 5
    for iid, grams in rows:
        if iid not in MASTER:
            raise KeyError(f"Unknown MASTER ID: {iid}")
        values = [value * grams / 100 for value in MASTER[iid]]
        detail.append((iid, grams, *values))
        totals = [total + value for total, value in zip(totals, values)]
    return detail, totals


def fmt_num(value: float, decimals: int = 1) -> str:
    return str(int(round(value))) if abs(value - round(value)) < 0.05 else f"{value:.{decimals}f}"


def render(*, path: Path, rid: str, title_ar: str, title_en: str, category: str,
           difficulty: str, cost: str, prep: str, total: str, tags: str, equip: str,
           ings: list[tuple[str, float]], steps: list[str], storage: str, reheat: str,
           notes: str, tips: str) -> None:
    detail, (kcal, protein, carbs, fat, fiber) = scale(ings)
    ingredient_rows = "\n".join(
        f"| {iid} | {NAMES[iid][0]} | {NAMES[iid][1]} | {fmt_num(grams)} |"
        for iid, grams, *_ in detail
    )
    work_rows = "\n".join(
        f"| {iid} | {fmt_num(grams)} | {fmt_num(k)} | {fmt_num(p)} | {fmt_num(c)} | {fmt_num(f)} | {fmt_num(fi)} |"
        for iid, grams, k, p, c, f, fi in detail
    )
    body = f"""# {rid} — {title_ar}

**معرّف الوصفة:** `{rid}`  
**الاسم الإنجليزي:** {title_en}  
**التصنيف:** {category} · **الحصص:** 1

> **Hero:** [PLACEHOLDER]

## البيانات الوصفية
| الحقل | القيمة |
|-------|-------|
| الصعوبة | {difficulty} |
| التكلفة | {cost} |
| الوقت النشط | {prep} |
| الوقت الإجمالي | {total} |

## الوسوم الرسمية
{tags}

## المعدات
{equip}

## المكونات (غرام · معرّفات القاموس)
| ID | Ingredient | State | g |
|----|------------|-------|--:|
{ingredient_rows}

## طريقة التحضير
{chr(10).join(f"{number}. {step}" for number, step in enumerate(steps, 1))}

## التغذية (محسوبة من القاموس)
### ورقة العمل
| ID | g | kcal | P | C | F | Fiber |
|----|--:|-----:|--:|--:|--:|------:|
{work_rows}
| **Total** | | **{fmt_num(kcal)}** | **{fmt_num(protein)}** | **{fmt_num(carbs)}** | **{fmt_num(fat)}** | **{fmt_num(fiber)}** |

### لكل حصة
| Servings | Serving weight (g) | kcal | Protein | Carbs | Fat | Fiber |
|--------:|------------------:|-----:|--------:|------:|----:|------:|
| 1 | {fmt_num(sum(grams for _, grams in ings))} | {fmt_num(kcal)} | {fmt_num(protein)} | {fmt_num(carbs)} | {fmt_num(fat)} | {fmt_num(fiber)} |

لكل حصة: **{fmt_num(kcal)} kcal · P{fmt_num(protein)} · C{fmt_num(carbs)} · F{fmt_num(fat)} · Fiber{fmt_num(fiber)}**  
**المصدر:** `dictionary/MASTER.md`

## التخزين
{storage}

## إعادة التسخين
{reheat}

## تجهيز الوجبات
{notes}

## نصائح الشيف
{tips}

## البدائل
—
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    print(f"OK {rid:8} -> {path.relative_to(ROOT)}")


RECIPES: list[dict] = []


def add(**kw) -> None:
    RECIPES.append(kw)


STEP_SETS = {
    "stew": [
        "جهّزي المكونات بالميزان؛ سخّني الحلة والزيت على نار متوسطة.",
        "شوّحي البصل والثوم 2–3 دقايق لحد ما يذبلوا وتطلع الريحة، من غير تحمير غامق.",
        "نزّلي الفراخ أو اللحمة وقلّبي لحد ما يتغير اللون؛ بعد الصلصة والخضار وطّي النار وغطي.",
        "سيبيها لحد الخضار يطرى والصوص يتقل، والبروتين من جوه مفيهوش أي لون وردي؛ قدّميها سخنة.",
    ],
    "rice": [
        "سخّني طاسة واسعة على نار متوسطة مع الزيت، وجهّزي الرز أو المكرونة المطبوخين.",
        "شوّحي البصل ثم البروتين والبهارات لحد ما ياخد لون خفيف؛ الفراخ لازم تبقى بيضا من جوه.",
        "ضيفي الخضار والصلصة أو الرز، وقلّبي 3–4 دقايق على نار هادية لحد ما كل حاجة تسخن بالتساوي.",
        "دوقي الملح في الآخر وقدّمي فورًا؛ لو هتتعبّى للمكتب برّديها تمامًا الأول.",
    ],
    "oven": [
        "سخّني الفرن على 200°م وجهّزي صينية بمسحة الزيت.",
        "اخلطي الحشوة أو التتبيلة كويس، ورصّي المكونات في طبقة واحدة من غير زحمة.",
        "ادخلي الصينية 18–30 دقيقة وقلّبي مرة في النص؛ الاستواء لما الوش يتحمّر والبروتين ميبقاش نيّ من جوه.",
        "سيبيها دقيقتين تهدى، ودوقي الملح قبل التقديم مع السلطة أو الرز.",
    ],
    "fish": [
        "نشّفي السمك أو الجمبري وتبّليه بالكمون والليمون والملح 5 دقايق.",
        "سخّني الطاسة والزيت على نار متوسطة عالية، وحطيه من غير ما تزنقي الطاسة.",
        "اطهي السمك 3–4 دقايق لكل ناحية، أو الجمبري لحد ما يبقى وردي ومعتم؛ السمك يتفتت بالشوكة.",
        "قلّبي الخضار دقيقة في نفس الطاسة وقدّمي فورًا عشان السمك ما ينشفش.",
    ],
    "egg": [
        "سخّني طاسة غير لاصقة على نار متوسطة مع الزيت، وشوّحي البصل والطماطم لحد ما يعملوا صوص خفيف.",
        "اعملي فراغات وانزلي بالبيض، أو قلّبيه مع الجبنة حسب الطبق.",
        "وطّي النار وغطي 5–7 دقايق؛ البياض لازم يمسك تمامًا والصفرار على مزاجك.",
        "قدّميه سخن مع العيش أو البطاطس، والملح في الآخر.",
    ],
    "cold": [
        "اغسلي الخضار وقطّعيه، واتأكدي إن أي فراخ مستخدمة مطبوخة وباردة.",
        "اخلطي المكونات في طبق واسع مع الزبادي أو الليمون والزيت والبهارات.",
        "دوقي وعدّلي الملح، وسيبيها 5 دقايق في التلاجة عشان الطعم يظبط.",
        "تتاكل باردة؛ للعلبة اقفليها كويس وخدي العيش لوحده عشان ما يطرّاش.",
    ],
    "wrap": [
        "سخّني الحشوة في طاسة على نار متوسطة لحد ما تبقى سخنة من النص.",
        "افردي التورتيلا وحطي الخس والخضار ثم الحشوة في المنتصف.",
        "لمي الجانبين ولفّيها مشدودة، وحمّصيها دقيقة لكل ناحية على نار متوسطة لو بتحبي.",
        "كليها فورًا؛ الفراخ أو الكفتة لازم تكون مستوية ومفيهاش لون نيّ.",
    ],
    "soup": [
        "سخّني الحلة والزيت على نار متوسطة، وشوّحي البصل والثوم دقيقتين لحد الريحة تطلع.",
        "ضيفي الخضار والفراخ والمية والبهارات، وسيبيها تغلي غلوة خفيفة.",
        "وطّي النار 15–20 دقيقة لحد الخضار يطرى والفراخ تبقى بيضا من جوه.",
        "دوقي وعدّلي الملح وقدّميها سخنة؛ لو تقيلة زوّدي مية سخنة.",
    ],
}


def card(path: str, rid: str, ar: str, en: str, category: str, ings: list[tuple[str, float]],
         kind: str, prep: str, total: str, cost: str = "متوسطة") -> None:
    add(path=BOOK / path, rid=rid, title_ar=ar, title_en=en, category=category,
        difficulty="سهل", cost=cost, prep=prep, total=total,
        tags="`Egyptian` · `Halal` · `Home cooking`", equip="حلة أو طاسة · ميزان مطبخ",
        ings=ings, steps=STEP_SETS[kind], storage="في علبة محكمة في التلاجة حتى يومين.",
        reheat="سخّني على نار هادية أو في الميكروويف لحد ما يسخن من النص.",
        notes="جهّزي الخضار والرز المطبوخ من قبلها لتوفير وقت اليوم.",
        tips="الملح في الآخر وبالراحة؛ دوقي قبل ما تقدّمي.")


DATA = [
("egyptian/r-001-ful-medames-egg.md","EGY-001","فول مدمس بالبيض","Ful Medames with Egg","مصري · إفطار",[("LG008",220),("EG001",55),("VG005",100),("VG006",100),("VG015",6),("FR005",12),("OL002",5),("SP004",2),("SP001",1)],"egg","8 د","15 د","اقتصادية"),
("egyptian/r-002-light-chicken-molokhia.md","EGY-002","ملوخية فراخ","Chicken Molokhia","مصري · غداء",[("CH001",180),("VG024",180),("RI001",150),("VG015",8),("OL002",6),("SP010",1),("SP001",1)],"stew","10 د","30 د","متوسطة"),
("egyptian/r-003-light-koshari.md","EGY-003","كشري","Homestyle Koshari","مصري · غداء",[("RI001",100),("LG002",120),("RI007",80),("LG001",70),("VG004",80),("VG020",120),("OL002",7),("SP004",2),("SP008",1)],"rice","18 د","35 د","اقتصادية"),
("egyptian/r-004-egyptian-kofta.md","EGY-004","كفتة","Egyptian Oven Kofta","مصري · عشاء",[("BF001",170),("VG004",50),("VG022",15),("RI012",12),("OL002",5),("SP004",2),("PO002",160),("VG005",100)],"oven","15 د","30 د","متوسطة"),
("egyptian/r-005-light-stuffed-zucchini.md","EGY-005","محشي كوسة","Stuffed Zucchini","مصري · غداء",[("VG002",350),("BF001",110),("RI001",100),("VG004",45),("VG020",120),("OL002",6),("SP004",1)],"stew","20 د","50 د","متوسطة"),
("egyptian/r-006-chicken-okra.md","EGY-006","بامية فراخ","Chicken Okra Stew","مصري · غداء",[("CH001",180),("VG025",200),("RI001",140),("VG004",50),("VG015",6),("VG020",120),("OL002",7),("SP004",1)],"stew","12 د","35 د","متوسطة"),
("egyptian/r-007-light-mesaka.md","EGY-007","مسقعة","Light Egyptian Moussaka","مصري · عشاء",[("VG013",300),("BF001",130),("VG004",50),("VG020",120),("OL002",8),("SP003",1),("VG005",100)],"oven","15 د","40 د","متوسطة"),
("egyptian/r-008-light-sayadieh.md","EGY-008","سمك على رز","White Fish with Rice","مصري · غداء",[("FH001",200),("RI001",160),("VG004",70),("OL002",7),("FR005",12),("SP004",2),("VG005",100)],"fish","10 د","25 د","متوسطة"),
("egyptian/r-009-lentil-soup-chicken.md","EGY-009","شوربة عدس","Lentil Soup with Chicken","مصري · شوربة",[("LG003",70),("CH001",120),("VG004",50),("VG010",60),("VG015",5),("OL002",5),("SP004",2),("FR005",10),("RI010",35)],"soup","10 د","30 د","اقتصادية"),
("egyptian/r-010-taameya-airfry.md","EGY-010","طعمية","Air-Fryer Taameya","مصري · إفطار",[("LG008",200),("VG004",40),("VG022",20),("VG015",6),("OL002",6),("SP004",2),("DY003",100),("VG005",100)],"oven","15 د","28 د","اقتصادية"),
("egyptian/r-011-light-chicken-fatteh.md","EGY-011","فتة فراخ","Light Chicken Fatteh","مصري · غداء",[("CH001",180),("RI001",140),("RI010",45),("DY001",120),("LG001",70),("VG015",6),("SA004",8),("OL002",5)],"rice","15 د","30 د","متوسطة"),
("egyptian/r-012-rice-vermicelli-chicken.md","EGY-012","أرز شعرية وفراخ","Rice Vermicelli with Chicken","مصري · غداء",[("CH001",180),("RI001",180),("RI008",20),("VG004",40),("OL002",6),("VG005",100)],"rice","10 د","25 د","متوسطة"),
("egyptian/r-013-tuna-tahini-salad.md","EGY-013","كبدة إسكندراني","Alexandrian Chicken Liver","مصري · غداء",[("LV001",200),("VG004",80),("VG003",100),("VG015",8),("OL002",7),("FR005",15),("SP004",2),("SP008",1),("RI010",50)],"stew","10 د","20 د","متوسطة"),
("egyptian/r-014-egyptian-shish-tawook.md","EGY-014","شيش طاووق","Egyptian Shish Tawook","مصري · غداء",[("CH001",200),("DY001",80),("VG003",120),("VG004",60),("FR005",15),("OL002",6),("SP003",2),("RI001",140)],"oven","15 د","30 د","متوسطة"),
("egyptian/r-015-office-ful-egg.md","EGY-015","فول سريع للمكتب","Quick Office Ful","مصري · إفطار",[("LG008",200),("EG003",100),("VG005",120),("VG006",120),("FR005",12),("OL002",5),("SP004",2),("RI010",45)],"cold","7 د","10 د","اقتصادية"),
("egyptian/r-016-turkey-molokhia.md","EGY-016","بسلة بالجزر فراخ","Chicken Peas and Carrots","مصري · غداء",[("CH001",180),("VG033",160),("VG010",100),("VG004",50),("VG020",110),("OL002",6),("RI001",140)],"stew","12 د","30 د","متوسطة"),
("egyptian/r-017-stuffed-peppers.md","EGY-017","فلفل محشي","Stuffed Peppers","مصري · غداء",[("VG003",300),("BF001",110),("RI001",100),("VG004",40),("VG020",120),("OL002",6),("SP004",1)],"oven","20 د","45 د","متوسطة"),
("egyptian/r-018-eggs-tomato-chicken.md","EGY-018","بيض بالطماطم","Eggs in Tomato Sauce","مصري · إفطار",[("EG001",110),("VG005",220),("VG004",50),("VG003",70),("OL002",5),("RI010",60)],"egg","8 د","18 د","اقتصادية"),
("egyptian/r-019-white-bean-chicken.md","EGY-019","فاصوليا بيضاء فراخ","White Beans with Chicken","مصري · غداء",[("LG005",180),("CH001",170),("VG004",50),("VG020",130),("VG015",6),("OL002",6),("RI001",120)],"stew","10 د","30 د","متوسطة"),
("egyptian/r-020-cucumber-yogurt-salad.md","EGY-020","سلطة زبادي خيار","Cucumber Yogurt Salad with Chicken","مصري · عشاء",[("DY001",200),("VG006",200),("CH001",100),("VG015",4),("VG022",10),("OL002",4),("RI010",45)],"cold","10 د","15 د","متوسطة"),
("egyptian/r-021-garlic-shrimp-alex.md","EGY-021","جمبري ثوم معتدل","Mild Alexandrian Garlic Shrimp","مصري · غداء",[("SH001",220),("VG015",10),("VG004",50),("VG005",150),("OL002",7),("FR005",15),("SP004",2),("RI001",140)],"fish","10 د","20 د","متوسطة"),
("egyptian/r-022-hummus-chicken-plate.md","EGY-022","حمص وفراخ","Chickpeas and Chicken Plate","مصري · غداء",[("LG001",180),("CH001",160),("SA004",18),("VG005",120),("VG006",120),("FR005",15),("OL002",4),("RI010",45)],"cold","10 د","20 د","متوسطة"),
("egyptian/r-023-bulgur-chicken.md","EGY-023","برغل وفراخ","Bulgur with Chicken","مصري · غداء",[("RI004",220),("CH001",180),("VG004",60),("VG003",100),("VG005",120),("OL002",6),("SP004",1)],"rice","10 د","25 د","متوسطة"),
("egyptian/r-024-lentil-rice-chicken.md","EGY-024","عدس وأرز وفراخ","Lentils Rice and Chicken","مصري · غداء",[("LG002",170),("RI001",150),("CH001",160),("VG004",50),("OL002",5),("SP004",2),("VG005",100)],"rice","10 د","25 د","متوسطة"),
("egyptian/r-025-cumin-potato-chicken.md","EGY-025","بطاطس كمون وفراخ","Cumin Potatoes with Chicken","مصري · غداء",[("PO002",280),("CH001",180),("VG004",50),("VG015",5),("OL002",6),("SP004",3),("FR005",15),("VG005",120)],"stew","12 د","25 د","متوسطة"),
("egyptian/r-026-baba-ghanoush-chicken.md","EGY-026","متبل باذنجان وفراخ","Baba Ghanoush with Chicken","مصري · عشاء",[("VG013",300),("CH001",160),("SA004",20),("DY001",80),("VG015",5),("FR005",15),("OL002",4),("RI010",55)],"oven","15 د","35 د","متوسطة"),
("egyptian/r-027-zucchini-turkey-kofta.md","EGY-027","كفتة رومي","Turkey Kofta with Zucchini","مصري · عشاء",[("TK001",180),("VG002",250),("VG004",50),("VG022",15),("RI012",12),("OL002",5),("SP004",2),("RI001",120)],"oven","15 د","30 د","متوسطة"),
("egyptian/r-028-taameya-bowl.md","EGY-028","حواوشي","Light Hawawshi","مصري · غداء",[("BF001",150),("RI010",90),("VG004",70),("VG003",100),("VG022",12),("OL002",4),("SP004",2)],"oven","12 د","25 د","متوسطة"),
("egyptian/r-029-lentil-mush-chicken.md","EGY-029","صينية بطاطس فراخ","Chicken Potato Tray Bake","مصري · غداء",[("CH001",200),("PO001",300),("VG004",70),("VG005",180),("VG003",100),("OL002",7),("SP003",2)],"oven","15 د","45 د","متوسطة"),
("egyptian/r-030-emergency-tuna-ful.md","EGY-030","علبة مكتب فراخ وأرز وخيار","Chicken Rice Cucumber Office Box","مصري · غداء",[("CH002",160),("RI001",170),("VG006",180),("VG005",120),("DY001",80),("FR005",12)],"cold","8 د","10 د","متوسطة"),
("breakfast/r-007-tuna-cucumber-toast.md","BRK-007","بيض بالطماطم على عيش","Tomato Eggs on Toast","إفطار",[("EG001",110),("VG005",180),("VG004",40),("OL002",4),("RI010",70)],"egg","8 د","16 د","اقتصادية"),
("breakfast/r-023-warm-tuna-tomato-toast.md","BRK-023","فول وجبنة قريش","Ful and Cottage Cheese","إفطار",[("LG008",200),("DY003",120),("VG005",120),("VG006",100),("OL002",4),("SP004",2),("RI010",45)],"cold","8 د","15 د","اقتصادية"),
("breakfast/r-030-emergency-yogurt-tuna.md","BRK-030","أومليت جبنة قريش","Cottage Cheese Omelet","إفطار",[("EG001",110),("DY003",120),("VG005",120),("VG004",30),("OL002",4),("RI010",50)],"egg","8 د","15 د","اقتصادية"),
("lunch/r-003-tuna-chickpea-bowl.md","LUN-003","بسلة بالجزر فراخ","Chicken Peas and Carrots","غداء",[("CH001",180),("VG033",170),("VG010",100),("VG004",50),("VG020",120),("OL002",6),("RI001",150)],"stew","10 د","30 د","متوسطة"),
("lunch/r-016-tuna-rice-corn-bowl.md","LUN-016","مكرونة بصلصة وكفتة خفيفة","Pasta with Light Kofta","غداء",[("BF001",150),("RI007",220),("VG004",50),("VG020",150),("OL002",5),("SP003",1)],"rice","12 د","25 د","متوسطة"),
("lunch/r-027-cold-tuna-pasta-salad.md","LUN-027","شاورما فراخ وعاء","Chicken Shawarma Bowl","غداء",[("CH001",190),("RI001",150),("VG007",80),("VG005",120),("VG006",120),("DY001",80),("OL002",5),("SP004",2)],"rice","12 د","25 د","متوسطة"),
("lunch/r-038-mediterranean-tuna-potato.md","LUN-038","صينية بطاطس وكفتة","Potato and Kofta Tray","غداء",[("BF001",170),("PO001",300),("VG004",60),("VG005",160),("OL002",7),("SP003",2)],"oven","15 د","45 د","متوسطة"),
("lunch/r-040-emergency-tuna-rice-cup.md","LUN-040","علبة مكتب دجاج مشوي وأرز","Grilled Chicken Rice Office Box","غداء",[("CH002",170),("RI001",180),("VG006",150),("VG005",120),("DY001",70),("FR005",10)],"cold","8 د","10 د","متوسطة"),
("dinner/r-024-warm-tuna-veg-quinoa.md","DIN-024","طاجن كوسة وفراخ","Chicken Zucchini Casserole","عشاء",[("CH001",180),("VG002",300),("VG004",50),("VG020",130),("DY003",80),("OL002",6),("RI001",100)],"oven","12 د","35 د","متوسطة"),
("dinner/r-028-tuna-steak-salad.md","DIN-028","سمك أبيض مشوي وسلطة","Grilled White Fish Salad","عشاء",[("FH001",220),("VG007",100),("VG005",160),("VG006",160),("OL002",6),("FR005",15),("PO002",180)],"fish","10 د","25 د","متوسطة"),
("dinner/r-040-emergency-yogurt-tuna-dinner.md","DIN-040","عشاء بيض وبطاطس","Egg and Potato Dinner","عشاء",[("EG001",110),("PO002",280),("VG005",140),("VG004",40),("OL002",5),("DY001",100)],"egg","8 د","18 د","اقتصادية"),
("snacks/r-005-tuna-lemon-snack.md","SNK-005","بيض مسلوق وطماطم","Boiled Eggs and Tomato","سناك",[("EG003",100),("VG005",180),("VG006",120),("FR005",8)],"cold","5 د","12 د","اقتصادية"),
("snacks/r-006-tuna-yogurt.md","SNK-006","قريش وخيار وزعتر","Cottage Cheese Cucumber and Zaatar","سناك",[("DY003",180),("VG006",180),("VG005",100),("SP004",3),("OL002",3),("RI010",35)],"cold","5 د","8 د","اقتصادية"),
("snacks/r-030-emergency-tuna-ricecake.md","SNK-030","حمص وعيش سن","Chickpeas and Whole Wheat Bread","سناك",[("LG001",130),("SA004",15),("FR005",10),("VG005",120),("RI010",55),("SP004",1)],"cold","5 د","8 د","اقتصادية"),
("wraps/r-002-tuna-cucumber-wrap.md","WRP-002","لفة شاورما خس","Chicken Shawarma Lettuce Wrap","لفات",[("CH001",170),("RI009",55),("VG007",80),("VG006",100),("VG005",100),("DY001",60),("OL002",4),("SP004",2)],"wrap","10 د","20 د","متوسطة"),
("wraps/r-020-emergency-tuna-cottage-wrap.md","WRP-020","لفة كفتة","Kofta Wrap","لفات",[("BF001",150),("RI009",55),("VG007",70),("VG004",40),("VG005",100),("DY001",50),("SP004",2)],"wrap","10 د","22 د","متوسطة"),
("soups/r-015-emergency-tuna-veg-soup.md","SOP-015","شوربة خضار وفراخ","Chicken Vegetable Soup","شوربة",[("CH001",150),("VG018",250),("VG004",50),("VG015",5),("OL002",5),("RI001",100),("SP004",1)],"soup","10 د","25 د","متوسطة"),
("saudi/r-020-emergency-tuna-yogurt-date.md","SAU-020","زبادي وتمر وصدور مشوية","Yogurt Dates and Grilled Chicken","سعودي · عشاء",[("CH001",170),("DY001",180),("FR006",35),("VG006",150),("RI010",45),("SP004",1)],"cold","8 د","20 د","متوسطة"),
]

for recipe in DATA:
    card(*recipe)


if __name__ == "__main__":
    assert len(RECIPES) >= 40
    for r in RECIPES:
        render(**r)
    print(f"Wrote {len(RECIPES)} recipes")
