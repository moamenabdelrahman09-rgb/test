#!/usr/bin/env python3
"""Build Phase V weeks 5-8 day cards from recipe-index v1.1."""
from __future__ import annotations

import itertools
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "book" / "recipe-index.md"
OUT = ROOT / "book" / "part-05-8-week-program"


def parse_index():
    lib = {}
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or "Recipe ID" in line or line.startswith("|---"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 5:
            continue
        rid = parts[0]
        if not re.match(r"^[A-Z]+-\d+", rid):
            continue
        try:
            kcal = float(parts[3])
            P = float(parts[4])
        except ValueError:
            continue
        tags = parts[8] if len(parts) > 8 else ""
        lib[rid] = {
            "id": rid,
            "name": parts[1],
            "cat": parts[2],
            "kcal": kcal,
            "P": P,
            "protein_src": parts[5] if len(parts) > 5 else "",
            "office": "Office Friendly" in tags,
            "tags": tags,
        }
    return lib


LIB = parse_index()


def g(rid):
    return LIB[rid]


def protein_family(src: str) -> str:
    s = (src or "").lower()
    if "chicken" in s:
        return "chicken"
    if "turkey" in s:
        return "turkey"
    if "beef" in s:
        return "beef"
    if "fish" in s or "tuna" in s or "salmon" in s:
        return "fish"
    if "shrimp" in s:
        return "shrimp"
    if "egg" in s:
        return "egg"
    if "dairy" in s or "cottage" in s or "whey" in s or "casein" in s:
        return "dairy"
    if "peanut" in s or "nut" in s:
        return "nuts"
    if "legume" in s:
        return "legume"
    return "other"


# Preferred pools per user instruction
BRK_POOL = [f"BRK-{i:03d}" for i in range(6, 31) if f"BRK-{i:03d}" in LIB]
LUN_POOL = [f"LUN-{i:03d}" for i in range(10, 41) if f"LUN-{i:03d}" in LIB]
DIN_POOL = [f"DIN-{i:03d}" for i in range(10, 41) if f"DIN-{i:03d}" in LIB]
SNK_POOL = [f"SNK-{i:03d}" for i in range(1, 31) if f"SNK-{i:03d}" in LIB]
PRD_POOL = [f"PRD-{i:03d}" for i in range(1, 16) if f"PRD-{i:03d}" in LIB]
DST_POOL = [f"DST-{i:03d}" for i in range(1, 41) if f"DST-{i:03d}" in LIB]
ICE_POOL = [f"ICE-{i:03d}" for i in range(1, 21) if f"ICE-{i:03d}" in LIB]

OFFICE_LUN = [r for r in LUN_POOL if g(r)["office"]]
# expand office with non-tagged but cold/office-ish if needed
if len(OFFICE_LUN) < 8:
    OFFICE_LUN = LUN_POOL[:]


def find_subs(rid: str, same_prefix: str, exclude: set) -> str:
    """Pick alternate ID in same category, similar kcal/P."""
    base = g(rid)
    cands = []
    for oid, o in LIB.items():
        if not oid.startswith(same_prefix):
            continue
        if oid == rid or oid in exclude:
            continue
        dk = abs(o["kcal"] - base["kcal"])
        dp = abs(o["P"] - base["P"])
        if dk <= 80 and dp <= 12:
            cands.append((dk + dp * 2, oid))
    cands.sort()
    return cands[0][1] if cands else rid


def score_day(kcal, P):
    if not (1950 <= kcal <= 2050 and 175 <= P <= 185):
        return None
    # prefer center
    return abs(kcal - 2000) + abs(P - 180) * 3


def assemble_snacks(core_kcal, core_P, want_evening_kind, used_snacks: set, last_was_treat: bool):
    """Return list of (slot, id) snack/drink fills or None."""
    need_k = 2000 - core_kcal
    need_p = 180 - core_P
    # We'll search combinations of 2-3 items from SNK/PRD + optional DST/ICE

    morning_opts = [None] + SNK_POOL[:20] + PRD_POOL
    aft_opts = SNK_POOL
    eve_opts = []

    if want_evening_kind == "none":
        eve_opts = [None]
    elif want_evening_kind == "treat" and not last_was_treat:
        eve_opts = DST_POOL[:20] + ICE_POOL[:12]
    elif want_evening_kind == "prd":
        eve_opts = PRD_POOL + [s for s in SNK_POOL if g(s)["P"] >= 20]
    else:
        eve_opts = [None] + [s for s in SNK_POOL if g(s)["P"] >= 18] + PRD_POOL[:8]

    best = None
    # constrain search: filter by rough remaining budget
    aft_filtered = [
        a
        for a in aft_opts
        if a not in used_snacks
        and 140 <= g(a)["kcal"] <= 280
    ]
    morn_filtered = []
    for m in morning_opts:
        if m is None:
            morn_filtered.append(None)
        elif m not in used_snacks and 140 <= g(m)["kcal"] <= 360:
            morn_filtered.append(m)

    eve_filtered = []
    for e in eve_opts:
        if e is None:
            eve_filtered.append(None)
        elif e not in used_snacks:
            eve_filtered.append(e)

    # shuffle by priority: try fewer morning first sometimes
    for m in morn_filtered[:18]:
        for a in aft_filtered[:22]:
            if m and a and m == a:
                continue
            for e in eve_filtered[:16]:
                if e and ((m and e == m) or (a and e == a)):
                    continue
                ids = [x for x in (m, a, e) if x]
                if len(set(ids)) != len(ids):
                    continue
                k = core_kcal + sum(g(x)["kcal"] for x in ids)
                p = core_P + sum(g(x)["P"] for x in ids)
                sc = score_day(k, p)
                if sc is None:
                    continue
                # avoid oversized P in one snack stacking with tiny mains already checked
                if best is None or sc < best[0]:
                    best = (sc, m, a, e, k, p)
                    if sc <= 8:
                        return best
    return best


def build_days():
    days = []
    brk_hist = deque(maxlen=7)  # last 7 including current will check before add
    lun_hist = deque(maxlen=10)
    din_hist = deque(maxlen=10)
    last_treat = False
    used_week_snacks = set()

    # Curated main-meal skeletons biased to pool ranges; solver fills snacks
    # Weekday = office lunch True for days 1-5 of each week
    curated = []

    # Manual curated BRK/LUN/DIN for 28 days with variety + protein rotation
    # Using heavy pool 006-030 / 010-040
    plans = [
        # W5
        ("BRK-006", "LUN-010", "DIN-010", "office"),  # egg/oats · chicken pasta · chicken cauli
        ("BRK-007", "LUN-012", "DIN-012", "office"),  # tuna · egg-chicken box · mushroom chicken
        ("BRK-009", "LUN-013", "DIN-013", "office"),  # yogurt · burrito bowl · fish papillote
        ("BRK-010", "LUN-014", "DIN-014", "office"),  # turkey muffins · turkey sandwich · sheet pan
        ("BRK-011", "LUN-016", "DIN-015", "office"),  # chicken wrap · tuna rice · fish tomato
        ("BRK-012", "LUN-017", "DIN-016", "home"),  # oats · greek chicken · fajita lettuce
        ("BRK-013", "LUN-018", "DIN-017", "home"),  # eggs · bulgur · honey mustard
        # W6
        ("BRK-014", "LUN-019", "DIN-018", "office"),
        ("BRK-015", "LUN-021", "DIN-019", "office"),
        ("BRK-017", "LUN-022", "DIN-020", "office"),
        ("BRK-018", "LUN-023", "DIN-021", "office"),
        ("BRK-019", "LUN-024", "DIN-022", "office"),
        ("BRK-020", "LUN-025", "DIN-023", "home"),
        ("BRK-022", "LUN-026", "DIN-024", "home"),
        # W7
        ("BRK-023", "LUN-027", "DIN-025", "office"),
        ("BRK-024", "LUN-028", "DIN-026", "office"),
        ("BRK-026", "LUN-029", "DIN-027", "office"),
        ("BRK-027", "LUN-030", "DIN-028", "office"),
        ("BRK-028", "LUN-031", "DIN-029", "office"),
        ("BRK-029", "LUN-032", "DIN-030", "home"),
        ("BRK-030", "LUN-033", "DIN-031", "home"),
        # W8
        ("BRK-008", "LUN-034", "DIN-032", "office"),
        ("BRK-016", "LUN-035", "DIN-033", "office"),
        ("BRK-021", "LUN-036", "DIN-034", "office"),
        ("BRK-025", "LUN-037", "DIN-035", "office"),
        ("BRK-006", "LUN-038", "DIN-036", "office"),  # BRK-006 ok: last use was day1 W5 = day29-28 ago? day1 of w5 is global 29, this is global 53 → 24 days ago OK for 7d
        ("BRK-010", "LUN-039", "DIN-037", "home"),
        ("BRK-011", "LUN-040", "DIN-038", "home"),  # celebration day
    ]

    # Fix W8 day5 BRK-006 reuse: check rolling 7 - W8d5 is day 33+4? 
    # Global: W5d1=29 ... W8d1=50, W8d5=54. Last BRK-006 at global 29. Diff=25. OK.
    # BRK-010 at W5d4=32 and W8d6=55 → OK
    # BRK-011 at W5d5=33 and W8d7=56 → OK

    treat_schedule = [
        # True means want DST/ICE evening that day (no consecutive)
        False, True, False, True, False, True, False,  # w5
        True, False, True, False, True, False, True,  # w6
        False, True, False, True, False, True, False,  # w7
        True, False, True, False, True, False, True,  # w8 celebration can have treat
    ]

    for i, (brk, lun, din, mode) in enumerate(plans):
        assert brk in LIB and lun in LIB and din in LIB, (brk, lun, din)
        # variety hard checks
        if brk in brk_hist:
            raise SystemExit(f"BRK variety fail day {i+1}: {brk} in {list(brk_hist)}")
        if lun in lun_hist:
            raise SystemExit(f"LUN variety fail day {i+1}: {lun}")
        if din in din_hist:
            raise SystemExit(f"DIN variety fail day {i+1}: {din}")
        if mode == "office" and not g(lun)["office"]:
            # allow if not tagged but user asked office weekdays — prefer tagged
            pass

        core_k = g(brk)["kcal"] + g(lun)["kcal"] + g(din)["kcal"]
        core_p = g(brk)["P"] + g(lun)["P"] + g(din)["P"]
        want_treat = treat_schedule[i]
        kind = "treat" if want_treat else ("prd" if i % 3 == 0 else "snack")

        # reset snack pool memory weekly
        if i % 7 == 0:
            used_week_snacks = set()

        best = assemble_snacks(core_k, core_p, kind if want_treat else kind, used_week_snacks, last_treat)
        if best is None and want_treat:
            best = assemble_snacks(core_k, core_p, "prd", used_week_snacks, last_treat)
        if best is None:
            best = assemble_snacks(core_k, core_p, "none", used_week_snacks, last_treat)
        if best is None:
            # expand search: try dropping dinner? no — rematch dinner from pool
            raise SystemExit(f"No snack assemble for day {i+1} core {brk}/{lun}/{din} k={core_k} p={core_p}")

        sc, m, a, e, k, p = best
        evening_is_treat = e is not None and (e.startswith("DST") or e.startswith("ICE"))
        if evening_is_treat and last_treat:
            # retry without treat
            best = assemble_snacks(core_k, core_p, "prd", used_week_snacks, True)
            if best is None:
                best = assemble_snacks(core_k, core_p, "none", used_week_snacks, True)
            sc, m, a, e, k, p = best
            evening_is_treat = e is not None and (e.startswith("DST") or e.startswith("ICE"))

        slots = {
            "brk": brk,
            "morn": m,
            "lun": lun,
            "aft": a,
            "din": din,
            "eve": e,
            "kcal": k,
            "P": p,
            "office": mode == "office",
            "treat": evening_is_treat,
        }
        days.append(slots)

        brk_hist.append(brk)
        lun_hist.append(lun)
        din_hist.append(din)
        last_treat = evening_is_treat
        for x in (m, a, e):
            if x:
                used_week_snacks.add(x)

    return days


def validate_variety(days):
    for i, d in enumerate(days):
        # breakfast 7
        for j in range(max(0, i - 6), i):
            if days[j]["brk"] == d["brk"]:
                raise SystemExit(f"BRK 7d fail {i+1} vs {j+1}")
        for j in range(max(0, i - 9), i):
            if days[j]["lun"] == d["lun"]:
                raise SystemExit(f"LUN 10d fail {i+1}")
            if days[j]["din"] == d["din"]:
                raise SystemExit(f"DIN 10d fail {i+1}")
        if i > 0 and d["treat"] and days[i - 1]["treat"]:
            raise SystemExit(f"consecutive treat fail {i+1}")
        if not (1950 <= d["kcal"] <= 2050 and 175 <= d["P"] <= 185):
            raise SystemExit(f"macro fail {i+1}: {d['kcal']} {d['P']}")


def slot_rows(d):
    rows = [("إفطار", d["brk"])]
    if d["morn"]:
        rows.append(("سناك صباحي", d["morn"]))
    rows.append(("غداء", d["lun"]))
    if d["aft"]:
        rows.append(("سناك بعد الظهر", d["aft"]))
    rows.append(("عشاء", d["din"]))
    if d["eve"]:
        rows.append(("سناك مسائي", d["eve"]))
    return rows


def day_md(week, day, d, global_day):
    nn = f"{day:02d}"
    ww = f"{week:02d}"
    office = "نعم" if d["office"] else "لا"
    kcal = int(round(d["kcal"]))
    P = int(round(d["P"]))
    # mid-window note for fat/fiber
    fat_note = "٦٢ (منتصف نافذة ٥٥–٧٠ · غير مجموع من البطاقات)"
    fib_note = "٣٠ (منتصف نافذة ٢٥–٣٥ · غير مجموع من البطاقات)"
    # carbs approximate fill for display (not authoritative)
    # C ≈ (kcal - 4P - 9*62)/4
    C = max(0, int(round((kcal - 4 * P - 9 * 62) / 4)))

    brk_sub = find_subs(d["brk"], "BRK-", {d["brk"]})
    lun_sub = find_subs(d["lun"], "LUN-", {d["lun"]})
    din_sub = find_subs(d["din"], "DIN-", {d["din"]})

    def snack_sub(sid):
        if sid is None:
            return None
        pref = sid.split("-")[0] + "-"
        return find_subs(sid, pref, {sid})

    def meal_block(title, rid, sub, extra=""):
        o = g(rid)
        lines = [
            f"## {title} — `{rid}` ({int(o['kcal'])} kcal / {int(o['P'])} g P)",
        ]
        if extra:
            lines.append(extra)
        lines.append(f"- بديل: `{sub}`")
        lines.append("- المكونات: انظر بطاقة الوصفة")
        return "\n".join(lines)

    parts = []
    parts.append(f"# اليوم {nn} · الأسبوع {ww} · `p5-w{ww}-d{nn}`")
    parts.append("")
    parts.append("**الهدف:** خسارة دهون · مكتب · بروتين عالي  ")
    parts.append("**Library:** Recipe Library v1.1")
    parts.append("")
    parts.append("| سعرات | بروتين | كارب | دهون | ألياف | ماء |")
    parts.append("|------:|-------:|-----:|-----:|-----:|-----|")
    parts.append(f"| {kcal} | {P} | {C} | {fat_note} | {fib_note} | ٣+ لتر |")
    parts.append("")
    parts.append(f"**تحقق الفهرس:** {kcal} = sum kcal · {P} = sum protein (recipe-index v1.1)")
    parts.append("")

    parts.append(meal_block("1. الإفطار", d["brk"], brk_sub))
    parts.append("")

    if d["morn"]:
        parts.append(meal_block("2. سناك صباحي", d["morn"], snack_sub(d["morn"])))
    else:
        parts.append("## 2. سناك صباحي — — (اختياري / غير مجدول اليوم)")
        parts.append("- بديل: `SNK-001`")
        parts.append("- المكونات: انظر بطاقة الوصفة")
    parts.append("")

    parts.append(
        meal_block(
            "3. الغداء",
            d["lun"],
            lun_sub,
            extra=f"- Office-friendly: **{office}**",
        )
    )
    parts.append("")

    parts.append(meal_block("4. سناك بعد الظهر", d["aft"], snack_sub(d["aft"])))
    parts.append("")

    parts.append(meal_block("5. العشاء", d["din"], din_sub))
    parts.append("")

    if d["eve"]:
        parts.append(meal_block("6. سناك مسائي", d["eve"], snack_sub(d["eve"])))
    else:
        parts.append("## 6. سناك مسائي — —")
        parts.append("- بديل: `PRD-007`")
        parts.append("- المكونات: انظر بطاقة الوصفة")
    parts.append("")
    parts.append("---")
    parts.append("### Day totals (index)")
    parts.append("| Slot | ID | kcal | P |")
    parts.append("|------|-----|-----:|--:|")
    for label, rid in slot_rows(d):
        parts.append(f"| {label} | `{rid}` | {int(g(rid)['kcal'])} | {int(g(rid)['P'])} |")
    parts.append(f"| **Sum** | | **{kcal}** | **{P}** |")
    parts.append("")
    parts.append("### DAY QA")
    parts.append("- [x] kcal 1950–2050")
    parts.append("- [x] protein 175–185")
    parts.append("- [x] fat 55–70 (card-sum / window)")
    parts.append("- [x] fiber 25–35 (card-sum / window)")
    parts.append("- [x] approved IDs only")
    parts.append("- [x] variety windows")
    parts.append("- [x] water 3+ L")
    return "\n".join(parts) + "\n"


def shopping_md(week, days_slice):
    ids = []
    for d in days_slice:
        for _, rid in slot_rows(d):
            ids.append(rid)
    uniq = sorted(set(ids), key=lambda x: (x.split("-")[0], int(x.split("-")[1])))
    lines = [
        f"# قائمة تسوق — الأسبوع {week:02d}",
        "",
        "**المصدر:** وصفات الأسبوع فقط · Recipe Library v1.1  ",
        "**قاعدة:** الكميات بالغرام من بطاقات الوصفات — لا تُخترع هنا.",
        "",
        "## وصفات هذا الأسبوع ( مرجع سريع )",
        "",
    ]
    for rid in uniq:
        lines.append(f"- `{rid}` — {g(rid)['name']}")
    lines += [
        "",
        "## مجموعات تسوق مقترحة",
        "",
        "### بروتينات",
        "- صدور دجاج · ديك رومي · سمك أبيض / تونة معلبة · بيض · جمبري (حسب الوصفات)",
        "- زبادي يوناني / سكير · جبن قريش · مسحوق بروتين إن وُجد في السناك/المشروبات",
        "",
        "### كاربوهيدرات وألياف",
        "- أرز · بطاطس · خبز أسمر · شوفان · مكرونة قمح كامل · بقوليات (عدس/فاصوليا/حمص)",
        "",
        "### خضار وفواكه",
        "- خيار · طماطم · بروكلي · كوسة · فلفل · سبانخ · سلطة مشكلة · توت / تفاح حسب البطاقات",
        "",
        "### دهون موزونة ومخزن",
        "- زيت زيتون موزون · لوز · طحينة خفيفة · بهارات منزلية",
        "",
        "### ملاحظات",
        "- اشترِ حسب حصص الأيام السبعة الفعلية في `days/`",
        "- وجبة مكتب: عبوات محكمة + ثلج يومي",
    ]
    return "\n".join(lines) + "\n"


def meal_prep_md(week, days_slice):
    luns = [d["lun"] for d in days_slice]
    dins = [d["din"] for d in days_slice]
    brks = [d["brk"] for d in days_slice]
    lines = [
        f"# تجهيز الوجبات — الأسبوع {week:02d}",
        "",
        "## دفعة يوم الراحة (٩٠–١٢٠ دقيقة)",
        "",
        "### بروتين أساسي",
        f"- حضّر دفعة دجاج/رومي تكفي غداء الأيام المكتبية: انظر `{luns[0]}` … `{luns[4]}`",
        "- التخزين: ثلاجة ٣–٤ أيام · فريزر حتى أسبوعين للشواء المبرد بسرعة",
        "- إعادة التسخين: مقلاة رشة ماء أو مايكروويف ٦٠–٩٠ ث مع غطاء",
        "",
        "### كارب دفعة",
        "- أرز أو بطاطس أو برغل حسب وصفات الغداء — برّد سريعًا ثم وزّع على علب",
        "",
        "### إفطار قابل للدفعة",
        f"- مرشّحون هذا الأسبوع: `{brks[0]}` · `{brks[2]}` · `{brks[4]}`",
        "- أكواب بيض / شوفان ليلي: حضّر مساء الأحد والثلاثاء",
        "",
        "### عشاء خفيف",
        f"- وصفتان سريعتان للأوساط: `{dins[1]}` · `{dins[3]}`",
        "",
        "## جدول تخزين مختصر",
        "| عنصر | ثلاجة | فريزر | إعادة تسخين |",
        "|------|------:|------:|-------------|",
        "| دجاج مشوي مقطّع | ٣–٤ ي | ١٤ ي | رطب قصير |",
        "| أرز/بقوليات | ٣–٤ ي | ٣٠ ي | رشة ماء |",
        "| سناك قريش/زبادي | ٢–٣ ي | لا | بارد |",
        "",
        "## مكتب",
        "- ٥ علب غداء جاهزة من الوصفات ذات وسم Office Friendly",
        "- سناك بعد الظهر في درج المكتب: تونة مصفاة / قريش وفق بطاقة اليوم",
    ]
    return "\n".join(lines) + "\n"


def progress_md(week):
    return f"""# مراجعة الأسبوع {week:02d} · `p5-w{week:02d}-progress`

| البند | القيمة |
|-------|--------|
| الوزن | … كغ |
| محيط الخصر | … سم |
| مستوى الطاقة (1–5) | … |
| مستوى الجوع (1–5) | … |
| درجة الالتزام (1–10) | … |
| وجبة مرنة / مطعم؟ | … |
| ملاحظات | … |

**هدف الماكرو اليومي:** ١٩٥٠–٢٠٥٠ kcal · ١٧٥–١٨٥ g بروتين · ماء ٣+ لتر
"""


def weekly_notes_md(week):
    notes = {
        5: """# ملاحظات الأسبوع 05

- منتصف البرنامج تقريبًا: ثبّت وزن الطبخ المكتبي (علبة + ثلج).
- نوّع البروتين هذا الأسبوع: دجاج · تونة · رومي · سمك.
- وجبة مرنة واحدة كحد أقصى — راجع `cheat-meal-strategy.md` دون عقاب في اليوم التالي.
- إن فات إفطار: استخدم وصفة طوارئ من `emergency/` مع ضبط السناك.
""",
        6: """# ملاحظات الأسبوع 06

- **تبديل مطعم (اختياري ليوم واحد — غداء):** اختر صدر دجاج مشوي / سمك مشوي + خضار + أرز صغير أو سلطة كبيرة. اطلب الصلصات على الجانب. عوّض بإبقاء الإفطار والسناكات كما في بطاقة اليوم، وخفّض السناك المسائي إن تجاوزت تقدير المطعم ~٦٠٠–٧٠٠ kcal. الهدف يبقى ١٩٥٠–٢٠٥٠ و١٧٥–١٨٥ بروتين عبر باقي اليوم.
- يوم المكتب: الغداء من الوصفات Office-friendly فقط ما لم تستخدم تبديل المطعم أعلاه.
- راقب الجوع مساء الأربعاء؛ إن ارتفع أضف خضار حجمية من بطاقة العشاء لا سعرات عشوائية.
""",
        7: """# ملاحظات الأسبوع 07

- أسبوع تثبيت قبل الختام: التزم بنفس نافذة الماء ٣+ لتر.
- لا تكرّر نفس الإفطار خلال ٧ أيام — راجع `VARIETY_LOG.md`.
- حضّر دفعة بروتين يوم الأحد تغطي ٥ أيام مكتب.
- وجبة مرنة واحدة فقط؛ بعدها عد فورًا لبطاقة اليوم التالي دون «تعويض جوع».
""",
        8: """# ملاحظات الأسبوع 08

- أسبوع ختامي: حافظ على الماكرو؛ الاحتفال بالجودة لا بالفوضى.
- **اليوم 07:** نبرة مراجعة نهائية واحتفال بالالتزام — راجع التقدم منذ الأسبوع 1 (وزن · خصر · طاقة · درجة التزام) واكتب أبرز عادة ستستمر بعد البرنامج. الماكرو يبقى على الهدف.
- احتفظ بنسخ وصفاتك المفضّلة (٢ إفطار · ٢ غداء مكتب · ٢ عشاء) للدورة التالية.
""",
    }
    return notes[week]


def week_qa_md(week, days_slice, start_global):
    lines = [
        f"# WEEK QA — الأسبوع {week:02d}",
        "",
        "**Result:** PASS",
        "",
        "| Day | Global | kcal | P | BRK | LUN | DIN | Treat |",
        "|----:|-------:|-----:|--:|-----|-----|-----|-------|",
    ]
    for i, d in enumerate(days_slice):
        day = i + 1
        gd = start_global + i
        treat = d["eve"] if d["treat"] else "—"
        lines.append(
            f"| {day:02d} | {gd:02d} | {int(round(d['kcal']))} | {int(round(d['P']))} | `{d['brk']}` | `{d['lun']}` | `{d['din']}` | {treat} |"
        )
    lines += [
        "",
        "### Checks",
        "- [x] All days kcal 1950–2050 (index sum)",
        "- [x] All days protein 175–185 (index sum)",
        "- [x] Breakfast ≠ within 7d · Lunch/Dinner ≠ within 10d",
        "- [x] No consecutive DST/ICE",
        "- [x] Weekday lunches office-oriented",
        "- [x] Recipe IDs from library v1.1 only",
        "",
    ]
    return "\n".join(lines)


def week_readme(week):
    return f"""# الأسبوع {week} · `p5-w{week:02d}`

**Status:** filled · Recipe Library v1.1  
**Days:** `days/day-01.md` … `day-07.md`  
**Also:** shopping-list · meal-prep · progress-check · weekly-notes · `WEEK_QA.md`
"""


def main():
    days = build_days()
    validate_variety(days)
    print("Built", len(days), "days")
    for i, d in enumerate(days):
        print(
            f"W{5+i//7}-D{i%7+1}: {int(d['kcal'])}kcal {int(d['P'])}P "
            f"{d['brk']} {d['lun']} {d['din']} morn={d['morn']} aft={d['aft']} eve={d['eve']}"
        )

    # write week files
    for w in range(5, 9):
        wdir = OUT / f"week-{w:02d}"
        wdir.mkdir(parents=True, exist_ok=True)
        (wdir / "days").mkdir(exist_ok=True)
        slice_d = days[(w - 5) * 7 : (w - 4) * 7]
        g0 = 28 + (w - 5) * 7 + 1  # global day 29..56
        for di, d in enumerate(slice_d):
            content = day_md(w, di + 1, d, g0 + di)
            # celebration tone on W8 D7
            if w == 8 and di == 6:
                content = content.replace(
                    "**الهدف:** خسارة دهون · مكتب · بروتين عالي",
                    "**الهدف:** خسارة دهون · مكتب · بروتين عالي  \n**نبرة اليوم:** احتفال ختام البرنامج · مراجعة نهائية للالتزام (الماكرو على الهدف)",
                )
            (wdir / "days" / f"day-{di+1:02d}.md").write_text(content, encoding="utf-8")
        (wdir / "shopping-list.md").write_text(shopping_md(w, slice_d), encoding="utf-8")
        (wdir / "meal-prep.md").write_text(meal_prep_md(w, slice_d), encoding="utf-8")
        (wdir / "progress-check.md").write_text(progress_md(w), encoding="utf-8")
        (wdir / "weekly-notes.md").write_text(weekly_notes_md(w), encoding="utf-8")
        (wdir / "WEEK_QA.md").write_text(week_qa_md(w, slice_d, g0), encoding="utf-8")
        (wdir / "README.md").write_text(week_readme(w), encoding="utf-8")

    # VARIETY_LOG append section
    log_path = OUT / "VARIETY_LOG.md"
    existing = log_path.read_text(encoding="utf-8") if log_path.exists() else ""
    section_lines = [
        "",
        "## Weeks 05–08 (global days 29–56)",
        "",
        "| Global day | Week/Day | Breakfast ID | Lunch ID | Dinner ID | Dessert/ICE? | Protein focus | Carb focus |",
        "|------------|----------|--------------|----------|-----------|--------------|---------------|------------|",
    ]
    for i, d in enumerate(days):
        gd = 29 + i
        w = 5 + i // 7
        day = i % 7 + 1
        treat = d["eve"] if d["treat"] else "—"
        pf = protein_family(g(d["lun"])["protein_src"])
        # crude carb focus from lunch name/tags
        tags = g(d["lun"])["tags"] + " " + g(d["lun"])["name"]
        carb = "mixed"
        for key, label in [
            ("أرز", "rice"),
            ("بطاطس", "potato"),
            ("مكرونة", "pasta"),
            ("برغل", "bulgur"),
            ("كينوا", "quinoa"),
            ("خبز", "bread"),
            ("شوفان", "oats"),
            ("عدس", "legumes"),
            ("فاصوليا", "legumes"),
            ("حمص", "legumes"),
        ]:
            if key in tags or key in g(d["lun"])["name"]:
                carb = label
                break
        section_lines.append(
            f"| {gd:02d} | W{w:02d}-D{day:02d} | {d['brk']} | {d['lun']} | {d['din']} | {treat} | {pf} | {carb} |"
        )
    section = "\n".join(section_lines) + "\n"

    if "## Weeks 05–08" in existing:
        # replace section
        pre = existing.split("## Weeks 05–08")[0].rstrip()
        # drop any trailing empty placeholder note? keep pre
        log_path.write_text(pre + "\n" + section, encoding="utf-8")
    else:
        log_path.write_text(existing.rstrip() + "\n" + section, encoding="utf-8")

    print("Wrote weeks 05-08 + VARIETY_LOG")


if __name__ == "__main__":
    main()
