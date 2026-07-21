# -*- coding: utf-8 -*-
"""Upgrade Diet.html: multi-col ingredients, Egyptian steps, fix broken macros."""
from __future__ import annotations

import re
from pathlib import Path

PATH = Path(r"d:\work\projects\Project-Atlas\book\export\Diet.html")

STYLE = """
<style id="diet-recipe-layout-v1">
/* Ingredients: several per row, name+weight+link together */
.digital-handbook .ingredient-lines,
.composed-manuscript .ingredient-lines {
  display: grid !important;
  grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  gap: 0.35rem 0.75rem !important;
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
  justify-content: flex-start !important;
  gap: 0.2rem 0.35rem !important;
  background: #f3f7f5 !important;
  border: 1px solid #dce8e1 !important;
  border-radius: 8px !important;
  padding: 0.32rem 0.55rem !important;
  margin: 0 !important;
  font-size: 0.86rem !important;
  line-height: 1.4 !important;
}
.digital-handbook .ingredient-lines .ing-name,
.composed-manuscript .ingredient-lines .ing-name {
  color: #17623d !important;
  font-weight: 600 !important;
  text-decoration: underline !important;
  text-underline-offset: 2px !important;
}
.digital-handbook .ingredient-lines .ing-qty,
.composed-manuscript .ingredient-lines .ing-qty {
  color: #1a1a1a !important;
  font-weight: 700 !important;
  white-space: nowrap !important;
  direction: ltr !important;
}
.digital-handbook .recipe-card ol.steps-detailed li,
.composed-manuscript .recipe-card ol.steps-detailed li {
  margin-bottom: 0.7rem !important;
  line-height: 1.75 !important;
}
@media print {
  .digital-handbook .ingredient-lines,
  .composed-manuscript .ingredient-lines {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  }
}
</style>
"""


def parse_calories(html: str) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for m in re.finditer(
        r'id="(cal-[^"]+)"[\s\S]*?سعرات <strong>([^<]+)</strong></span>\s*'
        r'<span>بروتين <strong>([^<]+)</strong></span>\s*'
        r'<span>كارب <strong>([^<]+)</strong></span>\s*'
        r'<span>دهون <strong>([^<]+)</strong></span>',
        html,
    ):

        def num(s: str) -> float:
            s = s.strip().replace("—", "0").replace("–", "0")
            try:
                return float(s)
            except ValueError:
                return 0.0

        out[m.group(1)] = {
            "kcal": num(m.group(2)),
            "p": num(m.group(3)),
            "c": num(m.group(4)),
            "f": num(m.group(5)),
        }
    return out


def parse_ings(block: str) -> list[tuple[str, str, float]]:
    items = []
    for m in re.finditer(
        r'href="#(cal-[^"]+)">([^<]+)</a><span class="ing-qty">\s*\(([^)]+)\)\s*</span>',
        block,
    ):
        qty = m.group(3).replace("جم", "").strip()
        try:
            g = float(qty)
        except ValueError:
            g = 0.0
        items.append((m.group(1), m.group(2).strip(), g))
    return items


def fmt_num(x: float) -> str:
    if abs(x - round(x)) < 0.05:
        return str(int(round(x)))
    return f"{x:.1f}"


def compute_macros(ings, cal):
    kcal = p = c = f = 0.0
    missing = []
    for cid, _name, g in ings:
        row = cal.get(cid)
        if not row:
            missing.append(cid)
            continue
        factor = g / 100.0
        kcal += row["kcal"] * factor
        p += row["p"] * factor
        c += row["c"] * factor
        f += row["f"] * factor
    return {
        "kcal": round(kcal),
        "p": round(p),
        "c": round(c, 1) if c < 100 else round(c),
        "f": round(f),
        "missing": missing,
    }


def name_has(names: list[str], *keys: str) -> bool:
    return any(any(k in n for k in keys) for n in names)


def is_egg_name(n: str) -> bool:
    if "بياض" in n or "صفار" in n or "بيضة" in n:
        return True
    if n.startswith("بيض") or " بيض" in f" {n}":
        return True
    return False


def build_steps(title: str, ings, equipment: str, facts: dict[str, str]) -> list[str]:
    names = [n for _, n, _ in ings]
    cook = facts.get("الطبخ", "") or facts.get("سوا", "")

    chicken = name_has(names, "دجاج", "فراخ", "ديك رومي")
    beef = name_has(names, "لحم", "بقري", "كفتة") or any(
        "مفروم" in n and not name_has([n], "دجاج", "فراخ", "رومي") for n in names
    )
    fish = name_has(names, "سمك", "سلمون", "تونة", "جمبري")
    egg = any(is_egg_name(n) for n in names)
    egg_pre_cooked = any(("مسلوق" in n and is_egg_name(n)) for n in names)
    rice = name_has(names, "أرز")
    pasta = name_has(names, "مكرونة")
    yogurt = name_has(names, "زبادي", "skyr", "قريش")
    oats = name_has(names, "شوفان")
    veg = name_has(
        names, "بصل", "طماطم", "فلفل", "جزر", "بسلة", "بازيلاء", "بامية", "ملوخية", "كوسة", "سبانخ"
    )
    oil = name_has(names, "زيت")
    has_sauce = name_has(names, "صلصة")
    has_molokhia = name_has(names, "ملوخية")

    no_cook = cook == "بدون طبخ"
    snackish = any(k in title for k in ("سناك", "زبادي", "تفاح", "لوز", "علبة", "موزون")) and not any(
        k in title for k in ("مشوي", "مقلي", "طاجن", "شوربة", "أومليت", "شكشوكة", "بيض")
    )
    if cook == "بدون طبخ" or (snackish and not chicken and not beef and not fish and not egg):
        no_cook = True

    steps: list[str] = [
        "وزّن كل المكونات بالجرام زي الجدول قبل ما تبدأ — خصوصًا الزيت والمكسرات والجبن؛ "
        "معلقة بالعين بتبوّظ الحساب."
    ]

    if no_cook or (yogurt and oats and not chicken and not egg):
        if oats:
            steps += [
                "في علبة محكمة، حط الشوفان مع الزبادي/الحليب والسوائل، وقلّب كويس لحد ما كل الحبة تتغطى.",
                "سيبها في التلاجة ٤–٨ ساعات (أو بالليل). القوام الصح: الشوفان طري ومش نشاف؛ لو تقيل زوّد شوية سائل.",
                "قبل الأكل زوّد الإضافات الموزونة (فاكهة/مكسرات) عشان المقرمش يفضل مقرمش.",
            ]
        elif yogurt:
            steps += [
                "حط الزبادي/الجبنة في الطبق الأول، وبعدين رتّب الفاكهة أو الخضار فوقيها.",
                "زوّد المكسرات أو البذور الموزونة في الآخر عشان متطرّاش.",
                "قلّب تقليبة خفيفة أو سيب الطبقات ظاهرة — المهم الحصة تفضل بالجرام المكتوب.",
            ]
        else:
            steps += [
                "رتّب المكونات الموزونة في الطبق أو العلبة من غير سوا.",
                "لو فيه ليمون أو بهارات، قلّب تقليبة سريعة عشان الطعم يتوزع.",
            ]
        steps.append("كل الحصة الموزونة بس؛ لو هتخزّن الباقي، سيبه ساقع في علبة محكمة.")
        return steps

    if veg or chicken or beef or fish:
        bits = []
        if chicken or beef:
            bits.append("قطّع البروتين مكعبات أو شرائح متساوية عشان يستوي مع بعض")
        if veg:
            bits.append("قطّع الخضار حجم متوسط (لا تخين أوي)")
        if bits:
            steps.append(
                "جهّز التقطيع: " + "، ".join(bits) + ". ابعد لوح النيء عن الجاهز للأكل (سلامة المطبخ)."
            )

    if oil and (chicken or beef or fish or veg or (egg and not egg_pre_cooked)):
        steps.append(
            "سخّن الطاسة/الحلة على نار متوسطة، وحط الزيت الموزون بس (متزودش بالعين). "
            "لما الزيت يدفى من غير ما يدخّن، ابدأ السوا."
        )

    if chicken:
        steps += [
            "شوّح الفراخ/الدجاج لحد ما لونها يتغيّر من برة ويبقى أبيض/ذهبي فاتح. "
            "متزحمهاش في الطاسة؛ لو الكمية كبيرة سوّيها على مرتين.",
            "الاستواء الآمن للدواجن: اللحم أبيض من جوه ومفيش سائل وردي، "
            "والحرارة الداخلية حوالي ٧٤°م لو عندك ترمومتر (توصية سلامة الأغذية).",
        ]
    elif beef:
        steps += [
            "شوّح اللحم على نار متوسطة–عالية دقايق لحد ما يتحمر من برة ويتفتّح لونه. "
            "صفي الدهن الزيادة لو ظهر، من غير ما ترمي التوابل.",
            "للحم المفروم: كسر التكتلات بملعقة خشب واستمر لحد ما مفيش لون وردي ظاهر.",
        ]
    elif fish:
        steps += [
            "تبّل السمك/السي فود بليمون وملح خفيف لو موجودين في الوصفة، وسيبه دقايق قليلة قبل السوا.",
            "اسوِ على نار متوسطة: السمك يستوي لما يتفتّت بسهولة بالشوكة ويبقى معتم مش شفاف. "
            "الجمبري جاهز لما يبقى وردي ويلف على شكل C مش O مفرطة.",
        ]

    if veg and (chicken or beef or has_sauce or any(k in title for k in ("بامية", "بسلة", "ملوخية"))):
        steps.append(
            "ضيف الخضار الأساسية وقلّب ٢–٣ دقايق عشان تاخد تشويحة وتطلع ريحتها قبل ما تنزل السوائل."
        )

    if has_sauce:
        steps.append(
            "صب الصلصة وشوية مية دافية بالظبط تغطي المكونات من غير ما تبوّظ القوام. "
            "غطّي ووطّي النار، وسيبها تهدي وتتقل."
        )
        if cook and cook not in ("—", ""):
            steps.append(
                f"وقت السوا التقريبي حسب البطاقة حوالي {cook} بعد الغليان الهادئ؛ "
                "بس اعتمد على القوام: الخضار طري والمرق متماسِك مش مية."
            )
        else:
            steps.append(
                "سيبها على نار هادية ١٥–٢٥ دقيقة حسب نوع الخضار، وافتح الغطا آخر كام دقيقة لو المرق خفيف."
            )
    elif has_molokhia:
        steps += [
            "لما الشوربة/المرق يهدى، نزل الملوخية وقلّب بهدوء. "
            "متغليهاش غليان جامد بعد ما تنزل عشان متغمقش وتفضل لونها حلو.",
            "التشة (توم + كزبرة على زيت سخن) في الآخر لو الوصفة فيها، واطفي بسرعة بعد الريحة.",
        ]

    if egg and not no_cook:
        if egg_pre_cooked:
            steps.append(
                "البيض المسلوق جهّزه: قشّره بعد مية بردة، وقدّمه جنب الطبق أو قطّعه على الوش."
            )
        elif "شكشوكة" in title or "بيض بالطماطم" in title:
            steps.append(
                "لما الصوص يهدى ويتقل شوية، اعمل فجوات واكسر البيض جواها. "
                "غطّي ٥–٨ دقايق: البياض ماسك والصفرار لسه طري (أو أكتر لو بتحب مستوي)."
            )
        elif "أومليت" in title or "اومليت" in title:
            steps.append(
                "اخفق البيض مع الملح الخفيف، صب في طاسة متوسطة النار، "
                "ولما الأطراف تمسك قلب أو لف الأومليت. متخليهوش على نار عالية عشان ينشف."
            )
        else:
            steps.append(
                "سوِّ البيض النيء على نار متوسطة–هادية لحد البياض يمسك. "
                "لو مسلوق من الوصفة: غليان ثم ١٢–١٣ دقيقة، وبعدين مية بردة عشان القشر يطلع سهل."
            )

    if rice and (
        chicken
        or beef
        or fish
        or has_sauce
        or has_molokhia
        or name_has(names, "بامية", "بسلة", "بازيلاء")
    ):
        steps.append(
            "قدّم مع الرز المطبوخ الموزون في الطبق — الرز جانب، والصوص/اللحم فوق أو جمب حسب ذوقك، "
            "من غير ما تزود رز بالعين."
        )
    elif pasta:
        steps.append("اخلط المكرونة المطبوخة الموزونة مع الصوص وهي سخنة عشان تتشرب الطعم.")

    steps += [
        "ظبّط الملح والفلفل والليمون في الآخر بعد ما تدوق — "
        "البهاّرات الجافة جراماتها صغيرة، متضاعفش الزيت.",
        "قدّم الحصة الموزونة بس. "
        "لو هتخزّن: برّد بسرعة خلال ساعتين، علبة محكمة في التلاجة ١–٣ أيام، "
        "وسخّن لحد ما يسخن من النص (مش دافي من الأطراف بس).",
    ]

    seen, uniq = set(), []
    for s in steps:
        if s not in seen:
            seen.add(s)
            uniq.append(s)
    return uniq


def extract_facts(card: str) -> dict[str, str]:
    return {
        m.group(1).strip(): m.group(2).strip()
        for m in re.finditer(
            r'<span class="fact-label">([^<]+)</span><strong>([^<]*)</strong>', card
        )
    }


def extract_equipment(card: str) -> str:
    m = re.search(r'class="equipment">.*?</p>', card, re.S)
    return m.group(0) if m else ""


def transform_card(card: str, cal) -> str:
    title_m = re.search(r'class="recipe-title">(.*?)</h3>', card)
    title = title_m.group(1).strip() if title_m else ""
    ings_m = re.search(r'<ul class="ingredient-lines">(.*?)</ul>', card, re.S)
    if not ings_m:
        return card
    ings = parse_ings(ings_m.group(0))
    facts = extract_facts(card)
    equipment = extract_equipment(card)

    old_macro = re.search(
        r'<div class="macro-strip"[^>]*>.*?سعرات <strong>([^<]+)</strong></span>\s*'
        r'<span>بروتين <strong>([^<]+)</strong></span>',
        card,
        re.S,
    )
    broken = False
    if old_macro:
        try:
            old_kcal = float(str(old_macro.group(1)).replace("—", "0") or 0)
        except ValueError:
            old_kcal = 0
        try:
            old_p = float(str(old_macro.group(2)).replace("غ", "").replace("—", "0").strip() or 0)
        except ValueError:
            old_p = 0
        broken = old_kcal <= 1 or old_p > 220

    macros = compute_macros(ings, cal)
    if broken and ings and len(macros["missing"]) <= 1:
        new_strip = (
            '<div class="macro-strip" aria-label="السعرات والماكروز لكل حصة">\n'
            f'      <span>سعرات <strong>{fmt_num(macros["kcal"])}</strong></span>\n'
            f'      <span>بروتين <strong>{fmt_num(macros["p"])} غ</strong></span>\n'
            f'      <span>كارب <strong>{fmt_num(macros["c"])} غ</strong></span>\n'
            f'      <span>دهون <strong>{fmt_num(macros["f"])} غ</strong></span>\n'
            f"    </div>"
        )
        card = re.sub(
            r'<div class="macro-strip"[^>]*>.*?</div>',
            new_strip,
            card,
            count=1,
            flags=re.S,
        )

    steps = build_steps(title, ings, equipment, facts)
    intro = (
        '<p class="steps-intro">وزّن كل حاجة بالجرام قبل ما تبدأ، وامشي على الخطوات بالترتيب. '
        "الشرح بالمصري وعملي عشان التنفيذ في المطبخ."
    )
    if equipment:
        em = re.search(r"المعدات:</span>\s*([^<]+)", equipment)
        if em:
            intro += f" جهّز: {em.group(1).strip()}."
    intro += "</p>"
    ol = (
        '<ol class="steps steps-detailed">\n'
        + "\n".join(f"<li>{s}</li>" for s in steps)
        + "\n</ol>"
    )

    card2, n = re.subn(
        r"<h4>طريقة (?:التحضير|السوا)</h4>\s*"
        r'(?:<p class="steps-intro">.*?</p>\s*)?'
        r'<ol class="steps steps-detailed">.*?</ol>',
        "<h4>طريقة السوا</h4>\n    " + intro + "\n    " + ol,
        card,
        count=1,
        flags=re.S,
    )
    if n:
        return card2
    return re.sub(
        r'<ol class="steps steps-detailed">.*?</ol>',
        ol,
        card,
        count=1,
        flags=re.S,
    )


def main() -> None:
    html = PATH.read_text(encoding="utf-8")
    # refresh style block
    html = re.sub(
        r'<style id="diet-recipe-layout-v1">.*?</style>\s*',
        "",
        html,
        count=1,
        flags=re.S,
    )
    html = html.replace("</head>", STYLE + "\n</head>", 1)

    cal = parse_calories(html)
    print(f"calorie entries: {len(cal)}")

    pattern = re.compile(r'<article class="recipe-card\b[^"]*"[^>]*>.*?</article>', re.S)
    cards = list(pattern.finditer(html))
    print(f"recipe cards: {len(cards)}")

    out, last, fixed = [], 0, 0
    for m in cards:
        out.append(html[last : m.start()])
        old = m.group(0)
        new = transform_card(old, cal)
        if re.search(r"سعرات <strong>([^<]+)</strong>", old) and re.search(
            r"سعرات <strong>([^<]+)</strong>", new
        ):
            if (
                re.search(r"سعرات <strong>([^<]+)</strong>", old).group(1)
                != re.search(r"سعرات <strong>([^<]+)</strong>", new).group(1)
            ):
                fixed += 1
        out.append(new)
        last = m.end()
    out.append(html[last:])
    new_html = "".join(out)
    PATH.write_text(new_html, encoding="utf-8")
    print(f"Wrote {PATH}")
    print(f"macro strips changed this pass: {fixed}")

    # verify EGY-016 has no bogus egg boil step
    m = re.search(
        r'id="recipe-EGY-016".*?<ol class="steps steps-detailed">(.*?)</ol>',
        new_html,
        re.S,
    )
    assert m
    steps = re.findall(r"<li>(.*?)</li>", m.group(1))
    bad = [s for s in steps if "البيض" in s or "سوِّ البيض" in s]
    print("EGY-016 steps:", len(steps), "egg-false-positives:", len(bad))
    for s in steps:
        print("-", s[:110])
    km = re.search(
        r'id="recipe-EGY-016"[\s\S]*?سعرات <strong>(\d+)</strong></span>\s*'
        r'<span>بروتين <strong>([^<]+)</strong></span>\s*'
        r'<span>كارب <strong>([^<]+)</strong></span>\s*'
        r'<span>دهون <strong>([^<]+)</strong></span>',
        new_html,
    )
    print("EGY-016 macros", km.groups() if km else None)


if __name__ == "__main__":
    main()
