# -*- coding: utf-8 -*-
"""Expand طريقة التحضير across all recipe cards — Egyptian Arabic, detailed steps.

Does NOT touch nutrition worksheets or ingredient grams.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book" / "part-04-recipes"

# Skip only if already reader-long (matches compose recipe-long threshold)
MIN_STEPS = 6
MIN_CHARS = 420


def parse_recipe(text: str) -> dict:
    rid_m = re.search(r"\*\*معرّف الوصفة:\*\*\s*`([^`]+)`", text)
    title_m = re.search(r"^#\s+(.+)", text, re.M)
    ings = re.findall(
        r"^\|\s*([A-Z]{2}\d{3})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|",
        text,
        re.M,
    )
    # fallback simpler table rows
    if not ings:
        ings2 = re.findall(r"^\|\s*([A-Z]{2}\d{3})\s*\|\s*([^|]+?)\s*\|", text, re.M)
        ings = [(a, b, "", "") for a, b in ings2 if a != "ID"]

    meta = {}
    for field in ("الوقت النشط", "الوقت الإجمالي", "الصعوبة"):
        mm = re.search(rf"\|\s*{field}\s*\|\s*([^|]+)\|", text)
        if mm:
            meta[field] = mm.group(1).strip()

    steps_m = re.search(
        r"##\s*(?:طريقة التحضير|التعليمات)\s*\n(.*?)(?:\n## |\Z)", text, re.S
    )
    body = steps_m.group(1).strip() if steps_m else ""
    return {
        "rid": rid_m.group(1) if rid_m else "",
        "title": title_m.group(1).strip() if title_m else "",
        "ings": [(a, b.strip(), c.strip(), d) for a, b, c, d in ings],
        "ids": {a for a, *_ in ings},
        "meta": meta,
        "steps_body": body,
        "step_count": len(re.findall(r"^\d+\.|^-", body, re.M)),
        "step_chars": len(body),
    }


def grams(ings: list, *prefs: str) -> str:
    for pref in prefs:
        for iid, name, _st, g in ings:
            if iid.startswith(pref) and g:
                return g
    return ""


def name_ar(ings: list, *prefs: str) -> str:
    # Prefer Arabic from title; else light mapping from English/dict name
    map_hint = {
        "CH": "الدجاج",
        "TK": "الرومي",
        "BF": "اللحم",
        "EG": "البيض",
        "FS": "السمك",
        "SH": "الجمبري",
        "LG": "البقول",
        "RC": "الأرز",
        "PT": "البطاطس",
        "YG": "الزبادي",
        "CH": "الدجاج",
    }
    for pref in prefs:
        for iid, _n, *_ in ings:
            if iid.startswith(pref):
                return map_hint.get(pref, "المكوّن")
    return "المكوّن"


def protein_label(ids: set[str]) -> str:
    if any(i.startswith("CH") for i in ids):
        return "الدجاج"
    if any(i.startswith("TK") for i in ids):
        return "الرومي"
    if any(i.startswith("BF") or i.startswith("BM") for i in ids):
        return "اللحم"
    if any(i.startswith("FS") or i.startswith("FH") for i in ids):
        return "السمك"
    if any(i.startswith("SH") or i.startswith("PR") for i in ids):
        return "الجمبري"
    if any(i.startswith("EG") for i in ids):
        return "البيض"
    if any(i.startswith("LV") for i in ids):
        return "الكبدة"
    if any(i.startswith("LG") for i in ids):
        return "البقول"
    return "البروتين"


def spice_bits(ings: list) -> str:
    spices = []
    for iid, name, *_ in ings:
        if not iid.startswith("SP"):
            continue
        n = name.lower().strip()
        if not n or n.replace(".", "").isdigit():
            continue
        if "cumin" in n or "كمون" in n:
            spices.append("كمون")
        elif "paprika" in n or "بابريكا" in n:
            spices.append("بابريكا")
        elif "black pepper" in n or "فلفل أسود" in n or n.startswith("pepper"):
            spices.append("فلفل أسود")
        elif "garlic" in n or "ثوم" in n:
            spices.append("ثوم باودر")
        elif "salt" in n or "ملح" in n:
            spices.append("ملح")
        elif "coriander" in n or "كزبرة" in n:
            spices.append("كزبرة")
        elif "oregano" in n or "زعتر" in n or "thyme" in n:
            spices.append("أعشاب")
        elif "chili" in n or "حرّ" in n or "شطة" in n or "cayenne" in n:
            spices.append("شطة")
        else:
            # take first arabic-looking or latin word token, skip pure numbers
            tok = re.split(r"\s+", name.strip())[0]
            if tok and not tok.replace(".", "").isdigit() and len(tok) > 1:
                spices.append(tok)
    out: list[str] = []
    for s in spices:
        if s not in out:
            out.append(s)
    if not out:
        return "ملح وفلفل خفيف"
    if len(out) == 1:
        return out[0]
    return " و".join(out[:-1]) + " و" + out[-1]


def fat_bits(ings: list) -> str:
    for iid, name, *_rest in ings:
        if iid.startswith("OL"):
            g = grams(ings, "OL")
            try:
                gf = float(g) if g else 0
            except ValueError:
                gf = 0
            if gf > 0:
                # show as int if whole
                g_txt = str(int(gf)) if gf == int(gf) else g
                label = "زيت زيتون" if "olive" in name.lower() else "زيت"
                return f"{g_txt} غ {label}"
            return "مسحة زيت خفيفة"
    return "مسحة زيت خفيفة"


def has_id(ids: set[str], *starts: str) -> bool:
    return any(any(i.startswith(s) for s in starts) for i in ids)


def expand_for(cat: str, info: dict) -> list[str]:
    ids = info["ids"]
    ings = info["ings"]
    title = info["title"]
    prot = protein_label(ids)
    spices = spice_bits(ings)
    fat = fat_bits(ings)
    total = info["meta"].get("الوقت الإجمالي", "")
    active = info["meta"].get("الوقت النشط", "")
    time_note = ""
    if total:
        time_note = f" (الوقت الإجمالي حوالي {total})"
    elif active:
        time_note = f" (الوقت النشط حوالي {active})"

    # Category / dish type detection from title + cat
    t = title.lower()
    is_air = cat == "air-fryer" or "قلاية" in title or "هواي" in t or "air" in t
    is_grill = cat == "grill" or "مشوي" in title or "شواية" in title
    is_soup = cat == "soups" or "شوربة" in title or "شربة" in title
    is_wrap = cat == "wraps" or "لفة" in title or "راب" in title or "تورتيلا" in title
    is_sauce = cat == "sauces" or "صلصة" in title or "صوص" in title or "ديپ" in title
    is_shake = cat == "protein-drinks" or "شيك" in title or "سموثي" in title or "مشروب" in title
    is_dessert = cat == "desserts" or cat == "ice-cream" or "آيس" in title or "حلى" in title or "كيك" in title
    is_egg = has_id(ids, "EG") and ("بيض" in title or "أومليت" in title or "شکش" in title or "شكشوك" in title or cat == "breakfast")
    has_rice = has_id(ids, "RC", "RZ")
    has_pasta = has_id(ids, "PA") or "مكرون" in title
    has_potato = has_id(ids, "PT", "PO") or "بطاطس" in title
    has_yogurt = has_id(ids, "YG", "DA") or "زبادي" in title
    has_veg = has_id(ids, "VG")
    g_prot = grams(ings, "CH", "TK", "BF", "BM", "FS", "FH", "SH", "LV", "EG", "LG")

    steps: list[str] = []

    if is_sauce:
        steps = [
            f"جهّزي وعاء صغير نظيف ووزني كل مكوّنات الصلصة بالجرام{time_note}.",
            f"افرمي أو اهرسي الثوم/البصل الناعم لو موجود، واخلطيه مع باقي المكونات السائلة ({fat} لو في الوصفة).",
            f"أضيفي البهارات ({spices}) شوية شوية وقلّبي كويس لحد القوام المتجانس من غير تكتلات.",
            "دوقي وعدّلي الملح والليمون في الآخر؛ الصلصة بتتأثر لو تسابت، فخليه خفيف في الأول.",
            "لو عايزاها أسمك سيبيها في التلاجة ١٠–١٥ د؛ لو أخف زوّدي مية أو زبادي معلقة صغيرة.",
            "احفظيها في علبة محكمة واستخدمي بالمعلقة الموزونة حسب يومك — متتهريش «بالعين».",
        ]
        return steps

    if is_shake:
        steps = [
            f"وزني المكونات الجافة والسائلة كلها بالجرام قبل الدمج{time_note}.",
            "حطي السوائل الأول في الخلاط (مية / حليب / زبادي) عشان الموتور ميتعلقش في الباودر.",
            "نزّلي البروتين أو الشوفان أو الفاكهة، وشغّلي الخلاط على سرعة متوسطة ٢٠–٣٠ ثانية.",
            "وقّفي وامسحي الجوانب بالمعلقة، وارجعي ١٠ ثواني لحد ما القوام ناعم من غير كتل.",
            "دوقي؛ لو تقيل زوّدي شوية سائل موزون، لو خفيف زوّدي مكعب تلج أو ثلج مجروش.",
            "اشربي فورًا أو عبّي في شيكبة محكمة وخليه ساعة في التلاجة بالكتير.",
        ]
        return steps

    if is_dessert:
        steps = [
            f"وزني كل المكونات بالجرام واتركي الزبدة/البيض ياخدوا حرارة الغرفة لو مذكورين{time_note}.",
            "اخلطي الجاف لوحده (دقيق/كاكاو/بيكنج) في وعاء، والسائل لوحده في وعاء تاني.",
            "اخلطي السائل على الجاف بالشوكة أو المضرب — من غير ما تعجني زيادة عشان القوام ميفقدش.",
            f"أضيفي البهارات/النكهات ({spices}) في الآخر وقلّبي مرتين بس.",
            "اخبزي أو جمّدي حسب الوصفة؛ راقبي اللون والقوام مش الساعة بس.",
            "سيبي الحلى يهدى شوية قبل التقطيع أو التقديم عشان يثبت شكلّه.",
            "خزّني في علبة محكمة في التلاجة حسب نوع الحلى، وقدّمي الحصة الموزونة فقط.",
        ]
        return steps

    if is_soup:
        steps = [
            f"وزني المكونات وقطّعي الخضار مكعبات متوسطة متساوية تقريبًا{time_note}.",
            f"في قدر على نار متوسطة، حطي {fat} وشوّحي البصل/الثوم ٣–٤ د لحد الريحة من غير حرق.",
            f"نزّلي {prot} المقطّع وقلّبي ٤–٦ د لحد ما سطحّه يغيّر لونه.",
            "ضيفي باقي الخضار وقلّبي دقيقة، بعدين غطّي بمية أو مرق سخنين لحد ما يستروا المكونات.",
            f"لما يغلي، وطّي نار هادية ١٥–٢٥ د. البهارات ({spices}) يفضّل معظمها في الآخر أو نص المدة.",
            "الاستواء: الخضار طري بالشوكة، والبروتين مستوي من جوه (فراخ أبيض / لحم مش وردي).",
            "عدّلي الملح والليمون في التقديم، وقدّمي كوب موزون مش مغرفة عشوائية.",
        ]
        return steps

    if is_wrap:
        steps = [
            f"جهّزي الحشو الأول: وزني {prot} والخضار والصوص بالجرام{time_note}.",
            f"لو البروتين ناي: تبّليه بـ{spices} و{fat} واشوِيه أو حمّريه على نار متوسطة لحد الاستواء الكامل.",
            "لو البروتين مستوي من قبل، قطّعيه شرائح رفيعة وسخّنيه دقيقة–دقيقتين بس عشان مينشفش.",
            "سخّني العيش/التورتيلا/ ورقة الخص ثواني عالناف أو طاسة جافة عشان تلين ومتتكسرش.",
            "رصّي: طبقة صوص رفيعة → بروتين → خضار → صوص خفيف تاني لو محتاج. متملّيش أكتر من إنك تلفّي بسهولة.",
            "لفّي بإحكام من الجناب للداخل، وقدّمي فورًا؛ لو هتتشالي للمكتب لفّي بورق وخليه ساقع.",
        ]
        return steps

    if is_air:
        g = g_prot or ""
        g_txt = f"{g} غ" if g else "الكمية المكتوبة"
        steps = [
            f"جفّفي {prot} كويس بمناديل مطبخ ووزنيه ({g_txt}){time_note}.",
            f"في وعاء صغير اخلطي {fat} مع {spices} وعصرة ليمون لو موجودة، ودهني أو دلّكي السطح كله.",
            "رتّبي القطع في سلة القلاية من غير تكويم؛ المسافة بينها تخلي اللون متساوي.",
            "سخّني القلاية إن جهازك بيدعم، وشغّلي حوالي ١٨٠–١٩٠°م. اقلبي مرة في منتصف الوقت.",
            "وقت تقريبي: صدور رفيعة ١٢–١٦ د، قطع أثخن ١٦–٢٠ د. راقبي اللون مش الرقم بس.",
            f"الاستواء: لون دهبي من برة، و{prot} مفيهوش جزء شفاف/وردي جوّا (فراخ داخلية ≥٧٤°م إن عندك ميزان حرارة).",
            "أريح دقيقتين قبل التقطيع عشان العصارة ترجع، وقدّمي مع الجانب الموزون في الوصفة.",
        ]
        return steps

    if is_grill or ("مشوي" in title and has_id(ids, "CH", "TK", "BF", "FS")):
        steps = [
            f"وزني {prot} وقطّعيه لشرائح أو قطع متساوية السمك قدر الإمكان{time_note}.",
            f"تبّلي بـ{fat} و{spices} وليمون لو موجود. سيبي تتبيلة ١٠–٣٠ د في التلاجة لو عندك وقت.",
            "سخّني الشواية أو الصينية أو الطاسة كويس قبل ما تنزّلي عشان يظهر لون محمر من غير ما ينشف جوّا.",
            f"اشوي على نار متوسطة–عالية، واقلبي مرة واحدة بس في النص. متدغطيش {prot} بالملقط.",
            "لو مع خضار: رصّي الخضار جنبًا أو صينية منفصلة؛ بيستوي أسرع من الصدور السميكة عادة.",
            "علامات الاستواء: عصارة صافية، اللون تغيّر للناحية التانية، ومفيش نيّ في المنتصف.",
            "اريح دقيقتين، قطّع ضد اتجاه الألياف لو فراخ، وقدّم مع الرز/الخضار الموزونين.",
        ]
        return steps

    # Egg-forward breakfast / shakshuka style
    if (is_egg and not has_id(ids, "CH", "BF", "FS")) or (
        has_id(ids, "EG") and cat == "breakfast" and not has_id(ids, "CH", "BF")
    ):
        steps = [
            f"وزني المكونات وقطّعي الخضار ناعم لو هتدخلي في الصوص{time_note}.",
            f"سخّني طاسة بـ{fat} على نار متوسطة، وشوّحي البصل/الطماطم/التوم لو موجودين لحد ما يلينوا.",
            f"عدّلي البهارات ({spices}) على الصوص دقيقتين عشان الريحة تطلع من غير ما الملح يزيد بدري.",
            "اكسري البيض في مكانات جاهزة أو اخفقيه للأومليت. وطّي النار.",
            "غطي ٥–٨ د للبيض العين (البياض ماسك والصفرار لسه طري) أو قلّبي الأومليت لما الأطراف تمسك.",
            "قدّمي فورًا مع العيش أو الجانب الموزون. الملح الأخير وبالراحة.",
        ]
        if has_id(ids, "LG"):  # ful + egg etc
            steps.insert(
                1,
                "دفّي الفول/البقول على نار هادية مع شوية البهارات، واهرسي جزء منه للقوام الكريمي.",
            )
        return steps[:8]

    # Tray bake / potato + protein
    if has_potato and has_id(ids, "CH", "BF", "TK", "EG"):
        steps = [
            f"سخّني الفرن ٢٠٠°م. قطّعي البطاطس مكعبات/شرائح متساوية، و{prot} قطع متناسقة{time_note}.",
            f"اخلطي الكل في صينية مع {fat} و{spices} وبصل لو موجود — تأكد إن كل حتة متدهونة.",
            "رصّي طبقة واحدة قدر الإمكان من غير تكويم عالي؛ لو كتير استخدمي صينيتين.",
            "ادخلي الفرن ٣٥–٤٠ د، وقلّبي مرة بعد ٢٠ د عشان اللون يتوزع.",
            "الاستواء: البطاطس طرية من جوه ذهبية من برة، والبروتين مستوي والعصارة صافية.",
            "طلّعي واستريحي ٣ د، وقدّمي الحصة الموزونة مع السلطة لو مكتوبة.",
        ]
        return steps

    # Pasta
    if has_pasta:
        steps = [
            f"اسلقي المكرونة في مية مملحة خفيف لحد الـal dente حسب النوع، وصفيها مع الاحتفاظ بكوب مية سلق{time_note}.",
            f"في طاسة: {fat} ثم بصل/ثوم، وبعدين {prot} لحد ما يغيّر لونه.",
            f"ضيفي الصلصة أو الخضار و{spices} وسيبي الصوص يتقل ٦–١٠ د على نار هادية.",
            "نزّلي المكرونة على الصوص وقلّبي دقيقتين. لو ناشف زوّدي معلقة من مية السلق.",
            "عدّلي الملح في الآخر. قدّمي فورًا بالحصة الموزونة مع سلطة خضراء لو موجودة.",
        ]
        if has_id(ids, "CH", "BF", "TK"):
            steps.insert(
                2,
                f"تأكد إن {prot} استوى من جوه قبل ما تطوّلي في غليان الصوص على الآخر.",
            )
        return steps

    # Rice bowls / plated protein + rice
    if has_rice and has_id(ids, "CH", "TK", "BF", "FS", "LG"):
        steps = [
            f"جهّزي الرز مطبوخ وموزون بالجرام الجاهز للأكل (مش معلقة من قدر مفتوح){time_note}.",
            f"وزني {prot} وقطّعيه. تبّلي بـ{spices} و{fat}.",
            f"اطبخي {prot} على نار متوسطة: تحمير/سلق/شوي حسب الوصفة لحد الاستواء الكامل.",
            "لو في صوص أو بصل محمر: جهّزيه في طاسة منفصلة على نار هادية لحد ما يتقل.",
            "في الطبق: طبقة رز → بروتين → خضار/صوص. متخلطيهمش وهم سخننين زيادة لو هتتشالي للمكتب.",
            "عدّلي الليمون والملح في الآخر، وكلّي الحصة كما هي من غير «تعبئة عين».",
        ]
        return steps

    # Lentils / beans mains
    if has_id(ids, "LG") and not is_sauce:
        steps = [
            f"صفّي البقول من مية العلبة أو المرق الزائد إن كانت مطبوخة{time_note}.",
            f"في قدر: {fat} ثم ثوم/بصل وشوّح دقيقة–دقيقتين.",
            f"نزّلي البقول مع {spices} وعصرة ليمون لو موجودة، وقلّبي على نار متوسطة ٥–٨ د.",
            "اهرسي جزء من البقول جوه القدر لو عايز قوام أسمك وكريمي، وزوّد مية معلقة لو ناشف.",
            f"لو الوصفة فيها {prot} تاني (بيض/فراخ): جهّزيه جنبًا وقدّميه فوق أو جنب البقول.",
            "الملح في الآخر. قدّم مع الخضار أو العيش الموزون في قائمة المكونات.",
        ]
        return steps

    # Fish / shrimp specific
    if has_id(ids, "FS", "FH", "SH", "PR"):
        steps = [
            f"نشّف {prot} كويس جدًا — المية الزيادة بتقلي التحمير{time_note}.",
            f"تبّلة سريعة: {spices} وليمون و{fat}. متسيبهاش ساعات عالليمون عشان السمك مايهريش.",
            "سخّن طاسة أو صينية كويس، وانزل القطع من غير زحمة.",
            "٣–٥ د لكل ناحية للسمك الرفيع؛ الجمبري ٢–٤ د لحد اللون الوردي والتقوّس.",
            "الاستواء: اللحم أبيض/وردي معتم ويتفتت أو يتشال بسهولة، مفيش طبقة شفافة نية.",
            "قدّم فورًا مع الجانب الموزون (رز/سلطة). عصرة ليمون أخيرة أحلى من الأول زيادة.",
        ]
        return steps

    # Liver
    if has_id(ids, "LV"):
        steps = [
            f"قطّعي الكبدة شرائح رفيعة وصفّيها من الدم، وجفّفيها كويس{time_note}.",
            f"طاسة سخنة جدًا بـ{fat}، ثم ثوم وفلفل — ريحة بس من غير حرق.",
            "نزّلي الكبدة على نار عالية وقلّبي بسرعة ٤–٦ د.",
            f"بهارات ({spices}) وليمون وملح في آخر دقيقة. متطولش عشان متبقاش ناشفة زي الجلد.",
            "قدّمي فورًا مع العيش أو الرز الموزون.",
        ]
        return steps

    # Snacks / simple assemblies
    if cat == "snacks" or (
        len(ings) <= 5 and not has_id(ids, "CH", "BF", "FS") and "سناك" in title.lower()
    ):
        steps = [
            f"وزني كل حاجة بالجرام من أول مرة — السناك بيتراكم بالعين بسرعة{time_note}.",
            "قطّعي الخضار أو جهّزي الجبن/الزبادي/الحمص كما في القائمة.",
            f"اخلطي أو رصّي المكونات مع {spices} لو مكتوبة، من غير زيت زيادة عن المكتوب.",
            "دوقي وعدّلي الملح بالراحة (القريش والجبنة أحيانًا مالحة وحدها).",
            "اتاكلي فورًا أو عبّي في علبة محكمة لو للمكتب، وبعيد عن السخن عشان الخص/الخيار ميهداش.",
            "متزوّديش «حتة كمان» من برّه الحصة — دي وجبة محسوبة برضه.",
        ]
        return steps

    # Saudi / egyptian / dinner / lunch generic cooked plate
    if has_id(ids, "CH", "TK", "BF", "BM"):
        cook_hint = "حمّري ثم غطي على نار هادية" if ("حمص" in title or "بصل" in title or "صلص" in title) else "شوّي أو حمّر ثم أكمل على نار متوسطة"
        steps = [
            f"وزني {prot} ({g_prot + ' غ' if g_prot else 'حسب الجدول'}) وقطّعيه قطع متناسقة{time_note}.",
            f"تبّلي بـ{spices} و{fat}. لو فيه زبادي أو ليمون في المكونات، دخلّيه في التتبيلة ١٠–٢٠ د.",
            f"سخّني القدر/الطاسة/الصينية، و{cook_hint} لحد ما سطح {prot} ياخد لون.",
            "ضيفي الخضار أو الصلصة أو البصل لو موجودين، وسيبي المزيج يتسبك على نار هادية حتى الاستواء.",
            f"علامات الاستواء: {prot} مفيهوش وردي جوّا، والعصارة صافية، والخضار طري بالشوكة.",
            "لو الوصفة مع رز أو عيش: وزني الجانب جاهز على الطبق، متغرفش زيادة.",
            "اريح دقيقة–دقيقتين، عدّلي الملح والليمون، وقدّمي الحصة كما هي.",
        ]
        return steps

    # Fallback for anything else
    steps = [
        f"اقري قائمة المكونات كاملة ووزني كل حاجة قبل ما تبدأي{time_note}.",
        f"حضّري التقطيع/التتبيلة: {spices} مع {fat} حسب الموجود.",
        "اطبخي المكوّن الأساسي على نار متوسطة أولًا، بعدين ضيفي الباقي بالتدريج.",
        "راقبي الاستواء من اللون والقوام مش من الوقت بس؛ الوقت في الجدول تقريبي.",
        "عدّلي الملح والأحماض (ليمون/خل) في الآخر.",
        "قدّمي الحصة الموزونة، وخزّني الباقي ساقع في علبة محكمة لو هيتاكل تاني يوم.",
    ]
    return steps


def replace_steps(text: str, steps: list[str]) -> str:
    block = "## طريقة التحضير\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n"
    if re.search(r"##\s*(?:طريقة التحضير|التعليمات)\s*$", text, re.M):
        new, n = re.subn(
            r"##\s*(?:طريقة التحضير|التعليمات)\s*\n(?:.*?\n)*?(?=\n## |\Z)",
            block + "\n",
            text,
            count=1,
            flags=re.S,
        )
        if n == 1:
            return new
        new2, n2 = re.subn(
            r"##\s*(?:طريقة التحضير|التعليمات)\s*\n.*",
            block,
            text,
            count=1,
            flags=re.S,
        )
        if n2 == 1:
            return new2
        raise RuntimeError("could not replace steps")

    # Insert before nutrition / storage if the section is missing entirely
    insert_before = re.search(
        r"^##\s*(التغذية|ورقة التغذية|التخزين|نصائح)",
        text,
        re.M,
    )
    if insert_before:
        i = insert_before.start()
        return text[:i] + block + "\n" + text[i:]
    return text.rstrip() + "\n\n" + block


def improve_storage_tips(text: str, info: dict) -> str:
    """Only fill clearly stubby storage/reheat with usable Arabic — skip if already decent."""
    prot = protein_label(info["ids"])

    def fill(section: str, content: str, text0: str) -> str:
        m = re.search(rf"##\s*{re.escape(section)}\s*\n(.*?)(?:\n## |\Z)", text0, re.S)
        if not m:
            return text0
        body = m.group(1).strip()
        if len(body) >= 40 and "PLACEHOLDER" not in body and body not in ("—", "-", "…"):
            return text0
        block = f"## {section}\n{content}\n"
        return re.sub(
            rf"##\s*{re.escape(section)}\s*\n(?:.*?\n)*?(?=\n## |\Z)",
            block + "\n",
            text0,
            count=1,
            flags=re.S,
        )

    text = fill(
        "التخزين",
        f"برّدي تمامًا ثم علبة محكمة في التلاجة ١–٣ أيام حسب نوع {prot}. لا تسيبي الأكل الساخن يقفل ويتقطّر.",
        text,
    )
    text = fill(
        "إعادة التسخين",
        "طاسة على نار هادية مع غطاء، أو مايكروويف مغطى دفعة قصيرة مع تقليب. زودي مية/مرق معلقة لو ناشف.",
        text,
    )
    return text


def parse_existing_steps(body: str) -> list[str]:
    lines = []
    for ln in body.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        ln = re.sub(r"^\d+\.\s*", "", ln)
        ln = re.sub(r"^[-*]\s*", "", ln)
        if ln:
            lines.append(ln)
    return lines


def enrich_existing(existing: list[str], info: dict) -> list[str]:
    """Keep dish-specific lines; pad with practical detail to reach reader length."""
    prot = protein_label(info["ids"])
    spices = spice_bits(info["ings"])
    out = list(existing)
    if not out or not out[0].startswith("وزّن"):
        out.insert(
            0,
            f"وزني كل المكونات بالجرام كما في الجدول قبل التقطيع أو التتبيلة — خصوصًا {prot}.",
        )
    out.append(
        f"علامات الاستواء مهمّة أكتر من الساعة: راقبي اللون والقوام. البهارات ({spices}) تعدّليها في الآخر بالذوق من غير مضاعفة الجرامات."
    )
    out.append(
        "قدّمي الحصة الموزونة فقط؛ لو هتخزّني باقي، برّدي بسرعة وعلبة محكمة في التلاجة."
    )
    # dedupe near-identical
    seen = set()
    uniq = []
    for s in out:
        key = s[:40]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(s)
    return uniq[:9]


def main(force: bool = False) -> None:
    updated = 0
    skipped = 0
    enriched = 0
    for path in sorted(BOOK.rglob("r-*.md")):
        text = path.read_text(encoding="utf-8")
        info = parse_recipe(text)
        cat = path.parent.name
        already_ok = info["step_count"] >= MIN_STEPS and info["step_chars"] >= MIN_CHARS
        if not force and already_ok:
            skipped += 1
            continue

        # Handcrafted Egyptian (and any already decent 4+ step cards): enrich, don't wipe
        existing = parse_existing_steps(info["steps_body"])
        keep_core = (
            not force
            and len(existing) >= 4
            and info["step_chars"] >= 180
            and cat in {"egyptian", "saudi"}
        )
        if keep_core:
            steps = enrich_existing(existing, info)
            enriched += 1
        else:
            steps = expand_for(cat, info)

        joined = "\n".join(steps)
        if len(joined) < 350:
            steps.append(
                "اشتغلي بالجرام المكتوب في الجدول، ومتبدّليش كميات على العين عشان حساب اليوم يفضل مضبوط."
            )
            joined = "\n".join(steps)
        new = replace_steps(text, steps)
        new = improve_storage_tips(new, info)
        path.write_text(new, encoding="utf-8")
        updated += 1
        print(f"OK {info['rid'] or path.name} ({cat}) steps={len(steps)} chars={len(joined)}")
    print(f"done updated={updated} enriched={enriched} skipped_already_long={skipped}")


if __name__ == "__main__":
    main(force=False)
