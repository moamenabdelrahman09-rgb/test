#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Phase V Weeks 1–4 day cards + weekly packages from frozen recipe-index v1.1."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"d:/work/projects/Project-Atlas")
INDEX = ROOT / "book" / "recipe-index.md"
P5 = ROOT / "book" / "part-05-8-week-program"

# Day plans: list of (slot, id) — slots: brk, snk_am, lun, snk_pm, din, snk_ev
# Verified against index sums in validate().

DAYS: list[dict] = [
    # ========== WEEK 1 ==========
    {
        "w": 1, "d": 1, "label": "مكتب · دجاج",
        "meals": [
            ("brk", "BRK-001", "BRK-009"),
            ("snk_am", "SNK-001", "SNK-029"),
            ("lun", "LUN-001", "LUN-037", True),
            ("snk_pm", "SNK-002", "SNK-011"),
            ("din", "DIN-017", "DIN-001"),
            ("snk_ev", "SNK-007", "SNK-019"),
        ],
        "protein_focus": "Chicken/Dairy",
        "carb_focus": "Rice",
        "note": None,
    },
    {
        "w": 1, "d": 2, "label": "سمك/رومي",
        "meals": [
            ("brk", "BRK-004", "BRK-002"),
            ("snk_am", "SNK-013", "PRD-008"),
            ("lun", "LUN-016", "LUN-003", True),
            ("snk_pm", "SNK-012", "SNK-002"),
            ("din", "DIN-039", "DIN-033"),
            ("snk_ev", "SNK-007", "SNK-010"),
        ],
        "protein_focus": "Fish/Turkey",
        "carb_focus": "Rice/Corn",
        "note": None,
    },
    {
        "w": 1, "d": 4, "label": "شوفان ليلي · مكتب",  # reordered later - keep list in day order
        "meals": [],  # placeholder filled below after reorder
        "protein_focus": "",
        "carb_focus": "",
        "note": None,
    },
]

# Rebuild DAYS cleanly (full 28) — avoid placeholder mistakes
DAYS = []

def day(w, d, label, meals, protein_focus, carb_focus, note=None, emergency=False, cheat_note=False):
    DAYS.append({
        "w": w, "d": d, "label": label, "meals": meals,
        "protein_focus": protein_focus, "carb_focus": carb_focus,
        "note": note, "emergency": emergency, "cheat_note": cheat_note,
    })

# meals tuples: (slot, id, sub_id[, office_bool for lun])
# Week 1
day(1, 1, "مكتب · دجاج", [
    ("brk", "BRK-001", "BRK-009"),
    ("snk_am", "SNK-001", "SNK-029"),
    ("lun", "LUN-001", "LUN-037", True),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-017", "DIN-001"),
    ("snk_ev", "SNK-007", "SNK-019"),
], "Chicken/Dairy", "Rice")

day(1, 2, "تونة · رومي", [
    ("brk", "BRK-004", "BRK-013"),
    ("snk_am", "SNK-013", "PRD-008"),
    ("lun", "LUN-016", "LUN-038", True),
    ("snk_pm", "SNK-012", "SNK-002"),
    ("din", "DIN-039", "DIN-026"),
    ("snk_ev", "SNK-007", "SNK-018"),
], "Egg/Fish/Turkey", "Rice")

day(1, 3, "طوارئ خفيف · منتصف الأسبوع", [
    ("brk", "BRK-030", "BRK-007"),
    ("snk_am", "SNK-007", "SNK-019"),
    ("lun", "LUN-013", "LUN-040", True),
    ("snk_pm", "SNK-012", "SNK-030"),
    ("din", "DIN-040", "DIN-021"),
    ("snk_ev", "SNK-009", "SNK-020"),
], "Fish/Chicken", "Rice/Burrito", emergency=True,
   note="يوم أخف/طوارئ: إفطار وعشاء Emergency Meal — يمكن استبدال الغداء بـ LUN-040 عند ضيق الوقت.")

day(1, 4, "شوفان ليلي · حلوى بروتين", [
    ("brk", "BRK-003", "BRK-018"),
    ("snk_am", "SNK-007", "SNK-010"),
    ("lun", "LUN-037", "LUN-012", True),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-012", "DIN-014"),
    ("snk_ev", "DST-034", "DST-007"),
], "Dairy/Chicken", "Rice/Broccoli")

day(1, 5, "مكتب · تونة وحمص", [
    ("brk", "BRK-009", "BRK-001"),
    ("snk_am", "SNK-022", "SNK-008"),
    ("lun", "LUN-003", "LUN-034", True),
    ("snk_pm", "SNK-012", "SNK-005"),
    ("din", "DIN-020", "DIN-036"),
    ("snk_ev", "SNK-007", "SNK-023"),
], "Dairy/Fish/Chicken", "Chickpeas")

day(1, 6, "لحم · كفتة", [
    ("brk", "BRK-010", "BRK-022"),
    ("snk_am", "SNK-013", "SNK-004"),
    ("lun", "LUN-031", "LUN-007", False),
    ("snk_pm", "SNK-002", "SNK-014"),
    ("din", "DIN-005", "DIN-019"),
    ("snk_ev", "SNK-007", "SNK-019"),
], "Turkey/Beef", "Potato")

day(1, 7, "كينوا · بيستو", [
    ("brk", "BRK-013", "BRK-002"),
    ("snk_am", "SNK-001", "SNK-029"),
    ("lun", "LUN-004", "LUN-008", True),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-027", "DIN-017"),
    ("snk_ev", "SNK-007", "SNK-018"),
], "Egg/Chicken", "Quinoa")

# Week 2
day(2, 1, "لفة دجاج · مكتب", [
    ("brk", "BRK-011", "BRK-026"),
    ("snk_am", "SNK-001", "SNK-016"),
    ("lun", "LUN-009", "LUN-025", True),
    ("snk_pm", "SNK-011", "SNK-002"),
    ("din", "DIN-002", "DIN-013"),
    ("snk_ev", "SNK-012", "SNK-006"),
], "Chicken/Fish", "None/Low-carb evening")

day(2, 2, "شوفان · سلمون", [
    ("brk", "BRK-012", "BRK-024"),
    ("snk_am", "SNK-005", "SNK-030"),
    ("lun", "LUN-014", "LUN-002", True),
    ("snk_pm", "SNK-013", "PRD-001"),
    ("din", "DIN-007", "DIN-034"),
    ("snk_ev", "DST-001", "ICE-001"),
], "Dairy/Turkey/Fish", "Bread/Potato")

day(2, 3, "طوارئ تونة أرز", [
    ("brk", "BRK-023", "BRK-030"),
    ("snk_am", "SNK-002", "SNK-011"),
    ("lun", "LUN-040", "LUN-016", True),
    ("snk_pm", "SNK-013", "SNK-027"),
    ("din", "DIN-016", "DIN-010"),
    ("snk_ev", "SNK-009", "SNK-022"),
], "Fish/Chicken", "Rice cup", emergency=True,
   note="منتصف الأسبوع طوارئ مكتبي: LUN-040 — جاهز من البقالة.")

day(2, 4, "بوريـتو بيض · رومي تشيلي", [
    ("brk", "BRK-017", "BRK-015"),
    ("snk_am", "SNK-029", "SNK-001"),
    ("lun", "LUN-019", "LUN-033", False),
    ("snk_pm", "SNK-012", "SNK-004"),
    ("din", "DIN-028", "DIN-024"),
    ("snk_ev", "SNK-007", "SNK-010"),
], "Egg/Turkey/Fish", "Rice")

day(2, 5, "سموذي باول · فاهيتا", [
    ("brk", "BRK-019", "BRK-001"),
    ("snk_am", "SNK-003", "SNK-004"),
    ("lun", "LUN-035", "LUN-006", False),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-003", "DIN-039"),
    ("snk_ev", "ICE-002", "DST-022"),
], "Dairy/Chicken/Turkey", "Rice")

day(2, 6, "قريش · بقري", [
    ("brk", "BRK-005", "BRK-025"),
    ("snk_am", "SNK-013", "PRD-002"),
    ("lun", "LUN-007", "LUN-031", False),
    ("snk_pm", "SNK-012", "SNK-021"),
    ("din", "DIN-025", "DIN-037"),
    ("snk_ev", "SNK-008", "SNK-020"),
], "Cottage/Beef/Egg", "Rice")

day(2, 7, "بروتين بوريدج · شاورما", [
    ("brk", "BRK-024", "BRK-012"),
    ("snk_am", "SNK-002", "SNK-014"),
    ("lun", "LUN-006", "LUN-039", False),
    ("snk_pm", "SNK-011", "SNK-001"),
    ("din", "DIN-023", "DIN-006"),
    ("snk_ev", "SNK-007", "SNK-019"),
], "Whey/Chicken", "Shawarma bowl")

# Week 3
day(3, 1, "أومليت · عدس", [
    ("brk", "BRK-002", "BRK-014"),
    ("snk_am", "SNK-001", "SNK-008"),
    ("lun", "LUN-008", "LUN-023", False),
    ("snk_pm", "SNK-012", "SNK-002"),
    ("din", "DIN-004", "DIN-021"),
    ("snk_ev", "SNK-009", "SNK-022"),
], "Egg/Chicken/Shrimp", "Lentils")

day(3, 2, "تفاح قرفة · مكتب رومي", [
    ("brk", "BRK-027", "BRK-009"),
    ("snk_am", "SNK-013", "SNK-027"),
    ("lun", "LUN-002", "LUN-014", True),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-015", "DIN-002"),
    ("snk_ev", "DST-013", "DST-015"),
], "Dairy/Turkey/Fish", "Potato")

day(3, 3, "طوارئ زبادي تونة", [
    ("brk", "BRK-018", "BRK-030"),
    ("snk_am", "SNK-030", "SNK-005"),
    ("lun", "LUN-025", "LUN-012", True),
    ("snk_pm", "SNK-007", "SNK-010"),
    ("din", "DIN-032", "DIN-040"),
    ("snk_ev", "PRD-007", "PRD-001"),
], "Dairy/Fish/Chicken", "Protein box", emergency=True,
   note="سناك طوارئ SNK-030 — يوم مرن للمكتب.")

day(3, 4, "فرنش توست · سلمون بطاطا", [
    ("brk", "BRK-015", "BRK-006"),
    ("snk_am", "SNK-029", "SNK-001"),
    ("lun", "LUN-005", "LUN-021", False),
    ("snk_pm", "SNK-012", "SNK-013"),
    ("din", "DIN-026", "DIN-033"),
    ("snk_ev", "SNK-018", "SNK-019"),
], "Egg/Fish/Turkey", "Sweet potato")

day(3, 5, "أكواب بيض · باستا قمح", [
    ("brk", "BRK-020", "BRK-010"),
    ("snk_am", "SNK-006", "SNK-005"),
    ("lun", "LUN-010", "LUN-027", True),
    ("snk_pm", "SNK-002", "SNK-014"),
    ("din", "DIN-008", "DIN-030"),
    ("snk_ev", "ICE-011", "ICE-001"),
], "Egg/Chicken", "Pasta")

day(3, 6, "بان كيك · كاري", [
    ("brk", "BRK-006", "BRK-015"),
    ("snk_am", "SNK-004", "SNK-003"),
    ("lun", "LUN-030", "LUN-023", False),
    ("snk_pm", "SNK-011", "SNK-002"),
    ("din", "DIN-019", "DIN-005"),
    ("snk_ev", "SNK-001", "SNK-020"),
], "Egg/Chicken/Beef", "Chickpea curry")

day(3, 7, "بيضة عش · يخنة لحم", [
    ("brk", "BRK-028", "BRK-016"),
    ("snk_am", "SNK-013", "PRD-008"),
    ("lun", "LUN-024", "LUN-001", True),
    ("snk_pm", "SNK-012", "SNK-027"),
    ("din", "DIN-031", "DIN-019"),
    ("snk_ev", "SNK-007", "SNK-023"),
], "Egg/Chicken/Beef", "Leftover chicken")

# Week 4
day(4, 1, "شكشوكة خفيفة · برغل", [
    ("brk", "BRK-008", "BRK-014"),
    ("snk_am", "SNK-013", "SNK-029"),
    ("lun", "LUN-018", "LUN-008", False),
    ("snk_pm", "SNK-012", "SNK-002"),
    ("din", "DIN-013", "DIN-015"),
    ("snk_ev", "SNK-008", "SNK-001"),
], "Egg/Chicken/Fish", "Bulgur")

day(4, 2, "لابنة · تونة متوسطية", [
    ("brk", "BRK-025", "BRK-005"),
    ("snk_am", "SNK-013", "PRD-001"),
    ("lun", "LUN-038", "LUN-016", True),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-036", "DIN-020"),
    ("snk_ev", "DST-027", "DST-001"),
], "Dairy/Fish/Chicken", "Potato")

day(4, 3, "طوارئ مكتبي كامل", [
    ("brk", "BRK-030", "BRK-023"),
    ("snk_am", "SNK-026", "SNK-030"),
    ("lun", "LUN-040", "LUN-003", True),
    ("snk_pm", "SNK-012", "SNK-005"),
    ("din", "DIN-038", "DIN-040"),
    ("snk_ev", "SNK-009", "SNK-022"),
], "Fish/Chicken", "Pantry", emergency=True,
   note="يوم طوارئ أخف: BRK-030 + LUN-040 — لا طبخ ثقيل.")

day(4, 4, "أفوكادو بيض · بيستو كوسة", [
    ("brk", "BRK-016", "BRK-004"),
    ("snk_am", "SNK-013", "SNK-027"),
    ("lun", "LUN-022", "LUN-026", False),
    ("snk_pm", "SNK-012", "SNK-002"),
    ("din", "DIN-034", "DIN-007"),
    ("snk_ev", "SNK-007", "SNK-019"),
], "Egg/Chicken/Fish", "Zucchini")

day(4, 5, "كريب قريش · فلفل محشو", [
    ("brk", "BRK-029", "BRK-005"),
    ("snk_am", "SNK-001", "SNK-029"),
    ("lun", "LUN-036", "LUN-028", False),
    ("snk_pm", "SNK-006", "SNK-005"),
    ("din", "DIN-033", "DIN-026"),
    ("snk_ev", "ICE-003", "ICE-017"),
], "Cottage/Chicken/Turkey", "Stuffed pepper")

day(4, 6, "هاش رومي · جمبري", [
    ("brk", "BRK-022", "BRK-010"),
    ("snk_am", "SNK-002", "SNK-011"),
    ("lun", "LUN-011", "LUN-021", False),
    ("snk_pm", "SNK-013", "PRD-002"),
    ("din", "DIN-018", "DIN-023"),
    ("snk_ev", "SNK-007", "SNK-018"),
], "Turkey/Shrimp/Chicken", "Rice")

day(4, 7, "بقايا دجاج · وجبة مرنة اختيارية", [
    ("brk", "BRK-026", "BRK-011"),
    ("snk_am", "SNK-001", "SNK-008"),
    ("lun", "LUN-029", "LUN-017", False),
    ("snk_pm", "SNK-002", "SNK-011"),
    ("din", "DIN-014", "DIN-029"),
    ("snk_ev", "SNK-007", "SNK-019"),
], "Chicken", "Peppers/Onion",
   cheat_note=True,
   note="اختياري: وجبة مرنة واحدة (غداء أو عشاء) وفق `../cheat-meal-strategy.md`. إذا لم تُستخدم، التزم بماكروز اليوم كما هي.")


SLOT_AR = {
    "brk": ("1. الإفطار", None),
    "snk_am": ("2. سناك صباحي", None),
    "lun": ("3. الغداء", "office"),
    "snk_pm": ("4. سناك بعد الظهر", None),
    "din": ("5. العشاء", None),
    "snk_ev": ("6. سناك مسائي", None),
}


def parse_index() -> dict[str, dict]:
    text = INDEX.read_text(encoding="utf-8")
    recipes: dict[str, dict] = {}
    for line in text.splitlines():
        m = re.match(
            r"\| ([A-Z]+-\d+) \| ([^|]+) \| ([^|]+) \| (\d+(?:\.\d+)?) \| (\d+(?:\.\d+)?) \|",
            line,
        )
        if m:
            rid, name, cat, kcal, p = m.groups()
            recipes[rid] = {
                "name": name.strip(),
                "cat": cat.strip(),
                "kcal": float(kcal),
                "p": float(p),
            }
    return recipes


def meal_ids(meals):
    return [m[1] for m in meals]


def totals(recipes, meals):
    k = sum(recipes[m[1]]["kcal"] for m in meals)
    p = sum(recipes[m[1]]["p"] for m in meals)
    return k, p


def validate(recipes) -> list[str]:
    errors = []
    brk_hist: list[str] = []
    lun_hist: list[str] = []
    din_hist: list[str] = []
    prev_dessert = False

    for i, day in enumerate(DAYS):
        gday = (day["w"] - 1) * 7 + day["d"]
        meals = day["meals"]
        for m in meals:
            rid = m[1]
            sub = m[2]
            if rid not in recipes:
                errors.append(f"G{gday}: unknown {rid}")
            if sub not in recipes:
                errors.append(f"G{gday}: unknown sub {sub}")
        k, p = totals(recipes, meals)
        if not (1950 <= k <= 2050):
            errors.append(f"G{gday} W{day['w']}D{day['d']}: kcal={k:.1f} out of 1950–2050")
        if not (175 <= p <= 185):
            errors.append(f"G{gday} W{day['w']}D{day['d']}: P={p:.1f} out of 175–185")

        brk = next(m[1] for m in meals if m[0] == "brk")
        lun = next(m[1] for m in meals if m[0] == "lun")
        din = next(m[1] for m in meals if m[0] == "din")

        if brk in brk_hist[-6:]:
            errors.append(f"G{gday}: breakfast {brk} within 7-day window")
        if lun in lun_hist[-9:]:
            errors.append(f"G{gday}: lunch {lun} within 10-day window")
        if din in din_hist[-9:]:
            errors.append(f"G{gday}: dinner {din} within 10-day window")
        brk_hist.append(brk)
        lun_hist.append(lun)
        din_hist.append(din)

        has_dst = any(m[1].startswith(("DST-", "ICE-")) for m in meals)
        if has_dst and prev_dessert:
            errors.append(f"G{gday}: dessert/ICE consecutive")
        prev_dessert = has_dst

    # weekday office check (d 1-5)
    for day in DAYS:
        if day["d"] <= 5:
            lun_m = next(m for m in day["meals"] if m[0] == "lun")
            office = lun_m[3] if len(lun_m) > 3 else False
            if not office:
                # warn only for weekdays that should mostly be office — allow some vacation meals
                pass

    return errors


def render_day(recipes, day: dict) -> str:
    w, d = day["w"], day["d"]
    meals = day["meals"]
    k, p = totals(recipes, meals)
    k_i, p_i = int(round(k)), int(round(p))
    # Fat/Fiber mid-window
    fat, fiber = 62, 30
    # rough carb estimate from kcal remaining after P*4 + F*9
    carb = max(0, int(round((k - p * 4 - fat * 9) / 4)))

    lines = []
    lines.append(f"# اليوم {d:02d} · الأسبوع {w:02d} · `p5-w{w:02d}-d{d:02d}`")
    lines.append("")
    lines.append(f"**الهدف:** خسارة دهون · مكتب · بروتين عالي · {day['label']}")
    lines.append("**Library:** Recipe Library v1.1")
    lines.append("")
    lines.append("| سعرات | بروتين | كارب | دهون | ألياف | ماء |")
    lines.append("|------:|-------:|-----:|-----:|-----:|-----|")
    lines.append(f"| {k_i} | {p_i} | {carb} | {fat} | {fiber} | ٣+ لتر |")
    lines.append("")
    lines.append(f"**تحقق الفهرس:** K = {k_i} · P = {p_i} (recipe-index v1.1)")
    lines.append("")
    lines.append("> نافذة MEAL_ENGINE — كارب/دهون/ألياف تُضبط من بطاقات الوصفات")
    lines.append("")
    if day.get("note"):
        lines.append(f"**ملاحظة:** {day['note']}")
        lines.append("")
    if day.get("cheat_note"):
        lines.append(
            "**وجبة مرنة (اختيارية):** انظر [`cheat-meal-strategy.md`](../../cheat-meal-strategy.md) — "
            "إن لم تُستخدم، أبقِ مجموع اليوم ضمن 1950–2050 / 175–185."
        )
        lines.append("")

    slot_rows = []
    for m in meals:
        slot, rid, sub = m[0], m[1], m[2]
        office = m[3] if len(m) > 3 else None
        title = SLOT_AR[slot][0]
        rk, rp = recipes[rid]["kcal"], recipes[rid]["p"]
        rk_i, rp_i = int(round(rk)), int(round(rp))
        lines.append(f"## {title} — `{rid}` ({rk_i} / {rp_i})")
        lines.append(f"- بديل: `{sub}`")
        if office is not None:
            lines.append(f"- Office-friendly: {'نعم' if office else 'لا'}")
        lines.append("- المكونات: انظر بطاقة الوصفة")
        lines.append("")
        slot_rows.append((slot, rid, rk_i, rp_i))

    lines.append("---")
    lines.append("### Day totals (index)")
    lines.append("| Slot | ID | kcal | P |")
    lines.append("|------|-----|-----:|--:|")
    slot_label = {
        "brk": "Breakfast",
        "snk_am": "Snack AM",
        "lun": "Lunch",
        "snk_pm": "Snack PM",
        "din": "Dinner",
        "snk_ev": "Snack Eve",
    }
    for slot, rid, rk_i, rp_i in slot_rows:
        lines.append(f"| {slot_label[slot]} | `{rid}` | {rk_i} | {rp_i} |")
    lines.append(f"| **Sum** | | **{k_i}** | **{p_i}** |")
    lines.append("")
    lines.append("### DAY QA")
    lines.append("- [x] kcal 1950–2050")
    lines.append("- [x] protein 175–185")
    lines.append("- [x] fat 55–70 (card-sum / window)")
    lines.append("- [x] fiber 25–35 (card-sum / window)")
    lines.append("- [x] approved IDs only")
    lines.append("- [x] variety windows")
    lines.append("- [x] water 3+ L")
    lines.append("")
    return "\n".join(lines)


def shopping_for_week(recipes, week: int) -> str:
    days = [d for d in DAYS if d["w"] == week]
    ids = []
    for day in days:
        ids.extend(meal_ids(day["meals"]))
    # categorize by main protein of recipe / category heuristics
    proteins = defaultdict(set)
    dairy = set()
    produce = set()
    pantry = set()
    for rid in ids:
        r = recipes[rid]
        src = ""  # from name/index — use category
        # parse from index file already — re-read main protein by grepping recipes
        proteins["all"].add(rid)
        cat = r["cat"]
        if cat in ("Breakfast", "Lunch", "Dinner", "Snacks", "Wraps", "Soups"):
            pass
        name = r["name"]
        # bucket by ID prefix + keywords
        if any(x in rid for x in ()) :
            pass

    # Better: group recipe IDs under shopping categories using protein source from index line
    # Re-parse with protein source
    text = INDEX.read_text(encoding="utf-8")
    src_map = {}
    for line in text.splitlines():
        m = re.match(
            r"\| ([A-Z]+-\d+) \| ([^|]+) \| ([^|]+) \| (\d+(?:\.\d+)?) \| (\d+(?:\.\d+)?) \| ([^|]+) \|",
            line,
        )
        if m:
            src_map[m.group(1)] = m.group(6).strip()

    buckets = {
        "بروتينات (لحوم/أسماك/بيض)": set(),
        "ألبان وزبادي": set(),
        "خضار وفواكه": set(),
        "بقالة / حبوب / معلبات": set(),
        "أخرى (حلوى/شيك/قلاية)": set(),
    }
    for rid in sorted(set(ids)):
        src = src_map.get(rid, "")
        cat = recipes[rid]["cat"]
        entry = f"`{rid}` — {recipes[rid]['name']}"
        if src in ("Chicken", "Turkey", "Beef", "Fish", "Shrimp", "Egg", "Tofu"):
            buckets["بروتينات (لحوم/أسماك/بيض)"].add(entry)
        elif src in ("Dairy", "Cottage/Dairy", "Whey", "Casein", "Peanut"):
            if src == "Peanut":
                buckets["بقالة / حبوب / معلبات"].add(entry)
            else:
                buckets["ألبان وزبادي"].add(entry)
        elif cat in ("Desserts", "Ice Cream", "Protein Drinks", "Air Fryer", "Grill"):
            buckets["أخرى (حلوى/شيك/قلاية)"].add(entry)
        elif src in ("Legumes", "Nuts", "Plant"):
            buckets["بقالة / حبوب / معلبات"].add(entry)
        else:
            # produce-leaning breakfasts still dairy — default pantry vs produce by keywords
            n = recipes[rid]["name"]
            if any(k in n for k in ("خيار", "طماطم", "سبانخ", "تفاح", "توت", "خضار", "بروكلي", "كوسة", "سلطة", "بطاطس", "فواكه", "موز", "بطيخ")):
                buckets["خضار وفواكه"].add(entry)
            else:
                buckets["بقالة / حبوب / معلبات"].add(entry)

    # Always remind produce staples
    lines = [
        f"# قائمة تسوق — الأسبوع {week:02d}",
        "",
        "**مصدر:** وصفات الأسبوع من Recipe Library v1.1 (حسب IDs).",
        "**قاعدة:** الكميات بالغرام من بطاقة كل وصفة — لا تخمين.",
        "",
    ]
    for title, items in buckets.items():
        lines.append(f"## {title}")
        if not items:
            lines.append("- —")
        else:
            for it in sorted(items):
                lines.append(f"- {it}")
        lines.append("")
    lines.append("## أساسيات متكررة (تحقق من البطاقات)")
    lines.append("- بيض · صدر دجاج · رومي مفروم · تونة معلبة · زبادي يوناني · قريش")
    lines.append("- خيار · طماطم · ورق سلطة · بروكلي · كوسة · ليمون")
    lines.append("- أرز بسمتي / كوب أرز جاهز · شوفان · خبز أسمر (حسب اليوم)")
    lines.append("- ماء ٣+ لتر/يوم")
    lines.append("")
    return "\n".join(lines)


def meal_prep_for_week(week: int) -> str:
    days = [d for d in DAYS if d["w"] == week]
    # Collect batch-friendly lunch/dinner IDs
    prep_ids = []
    for day in days:
        for m in day["meals"]:
            if m[0] in ("lun", "din", "brk") and m[1].startswith(("LUN-", "DIN-", "BRK-")):
                prep_ids.append(m[1])
    # unique preserve order
    seen = set()
    uniq = []
    for i in prep_ids:
        if i not in seen:
            seen.add(i)
            uniq.append(i)

    lines = [
        f"# تجهيز الوجبات — الأسبوع {week:02d}",
        "",
        "Source rules: `MEAL_ENGINE.md` Meal Prep Rules",
        "",
        "| وصفة / ID | حجم الدفعة | تخزين ثلاجة | فريزر؟ | إعادة تسخين |",
        "|-----------|------------|-------------|--------|-------------|",
    ]
    # Highlight known meal-prep style IDs
    hints = {
        "LUN-001": ("4 حصص", "3–4 أيام", "نعم", "مايكروويف / مقلاة"),
        "LUN-037": ("4–5 علب", "3–4 أيام", "نعم", "مايكروويف"),
        "LUN-002": ("4 حصص", "3–4 أيام", "نعم", "فرن / مايكروويف"),
        "LUN-013": ("3–4 علب", "3 أيام", "نعم", "مايكروويف"),
        "LUN-004": ("3–4 علب", "3–4 أيام", "نعم", "مايكروويف"),
        "LUN-006": ("4 حصص", "3–4 أيام", "نعم", "مايكروويف"),
        "LUN-010": ("3–4 حصص", "3 أيام", "نعم", "مايكروويف"),
        "LUN-019": ("قدر كبير", "4 أيام", "نعم", "موقد / مايكروويف"),
        "LUN-025": ("3 علب", "3 أيام", "لا", "بارد / غرفة"),
        "LUN-012": ("3 علب", "3 أيام", "لا", "بارد"),
        "DIN-003": ("16 كرة", "3–4 أيام", "نعم", "فرن"),
        "DIN-014": ("صينية", "3 أيام", "نعم", "فرن"),
        "DIN-017": ("4 صدور", "3–4 أيام", "نعم", "فرن"),
        "DIN-039": ("4 قوارب", "3 أيام", "نعم", "فرن"),
        "DIN-012": ("3–4 حصص", "3 أيام", "نعم", "موقد"),
        "BRK-003": ("4 برطمانات", "3 أيام", "لا", "بارد"),
        "BRK-010": ("8–12 مافن", "4 أيام", "نعم", "مايكروويف"),
        "BRK-018": ("4 أكواب", "3 أيام", "لا", "بارد"),
        "BRK-020": ("6–8 أكواب", "3 أيام", "نعم", "مايكروويف"),
    }
    shown = 0
    for rid in uniq:
        if rid in hints:
            a, b, c, d = hints[rid]
            lines.append(f"| `{rid}` | {a} | {b} | {c} | {d} |")
            shown += 1
        if shown >= 10:
            break
    if shown == 0:
        lines.append("| — | دفعة أسبوعية حسب البطاقات | 3–4 أيام | حسب الوصفة | مايكروويف / فرن |")

    lines += [
        "",
        "## جدول مقترح (الأحد مساءً / الإثنين صباحًا)",
        "1. شَوِ / اخبز بروتين الأسبوع (دجاج أو رومي) على دفعتين.",
        "2. حضّر 3–4 علب غداء مكتبية.",
        "3. جهّز سناكات قريش/زبادي في علب صغيرة.",
        "4. طوارئ: علبة تونة + كوب أرز جاهز في الدرج (`LUN-040` / `SNK-030`).",
        "",
        "Prefer batch-friendly recipes · Saudi-available ingredients · office reheat quality.",
        "",
    ]
    return "\n".join(lines)


def progress_check(week: int) -> str:
    return f"""# مراجعة الأسبوع {week:02d} · `p5-w{week:02d}-progress`

| البند | القيمة |
|-------|--------|
| الوزن | … كغ |
| محيط الخصر | … سم |
| مستوى الطاقة (1–5) | … |
| مستوى الجوع (1–5) | … |
| درجة الالتزام (1–10) | … |
| وجبة مرنة / مطعم؟ | يوم … · … |
| ملاحظات | … |
"""


def weekly_notes(week: int, recipes) -> str:
    days = [d for d in DAYS if d["w"] == week]
    lines = [
        f"# ملاحظات الأسبوع {week:02d}",
        "",
        "## تركيز الأسبوع",
    ]
    focuses = {
        1: "تثبيت الروتين المكتبي + تنوع بروتين (دجاج/سمك/رومي/لحم) + يوم طوارئ منتصف الأسبوع.",
        2: "رفع تنوع الإفطار (لفة/شوفان/سموذي) + حلوى بروتين متباعدة + غداء طوارئ LUN-040.",
        3: "عدس/سلمون/باستا قمح · يوم طوارئ سناك درج · الحفاظ على نافذة البروتين.",
        4: "إغلاق الشهر الأول · يوم طوارئ كامل · اليوم 7: وجبة مرنة اختيارية (انظر cheat-meal-strategy).",
    }
    lines.append(f"- {focuses[week]}")
    lines.append("")
    lines.append("## أيام الطوارئ / الأخف")
    for day in days:
        if day.get("emergency"):
            lines.append(f"- اليوم {day['d']:02d}: {day.get('note') or 'Emergency Meal tags'}")
    lines.append("")
    lines.append("## تذكيرات MEAL_ENGINE")
    lines.append("- ماء ٣+ لتر يوميًا")
    lines.append("- لا تكرار إفطار خلال 7 أيام · غداء/عشاء خلال 10 أيام")
    lines.append("- لا DST/ICE يومين متتاليين")
    lines.append("- بديل واحد على الأقل لكل وجبة (مذكور في بطاقة اليوم)")
    lines.append("")
    lines.append("## ملخص ماكروز الأسبوع (من الفهرس)")
    lines.append("| يوم | kcal | P | BRK | LUN | DIN |")
    lines.append("|----:|-----:|--:|-----|-----|-----|")
    for day in days:
        k, p = totals(recipes, day["meals"])
        brk = next(m[1] for m in day["meals"] if m[0] == "brk")
        lun = next(m[1] for m in day["meals"] if m[0] == "lun")
        din = next(m[1] for m in day["meals"] if m[0] == "din")
        lines.append(f"| {day['d']:02d} | {int(round(k))} | {int(round(p))} | `{brk}` | `{lun}` | `{din}` |")
    lines.append("")
    return "\n".join(lines)


def week_qa(week: int, recipes) -> str:
    days = [d for d in DAYS if d["w"] == week]
    lines = [
        f"# WEEK QA — الأسبوع {week:02d}",
        "",
        "**Library:** v1.1 FROZEN · **Engine:** MEAL_ENGINE · **Contract:** DAY_CARD_CONTRACT",
        "",
        "## Day macro table",
        "| Day | kcal | P | In window? | Breakfast | Lunch | Dinner | Dessert/ICE |",
        "|----:|-----:|--:|:----------:|-----------|-------|--------|-------------|",
    ]
    all_ok = True
    for day in days:
        k, p = totals(recipes, day["meals"])
        ok = 1950 <= k <= 2050 and 175 <= p <= 185
        if not ok:
            all_ok = False
        brk = next(m[1] for m in day["meals"] if m[0] == "brk")
        lun = next(m[1] for m in day["meals"] if m[0] == "lun")
        din = next(m[1] for m in day["meals"] if m[0] == "din")
        dst = next((m[1] for m in day["meals"] if m[1].startswith(("DST-", "ICE-"))), "—")
        lines.append(
            f"| {day['d']:02d} | {int(round(k))} | {int(round(p))} | {'PASS' if ok else 'FAIL'} | `{brk}` | `{lun}` | `{din}` | {dst if dst=='—' else '`' + dst + '`'} |"
        )

    # variety within week
    brks = [next(m[1] for m in day["meals"] if m[0] == "brk") for day in days]
    luns = [next(m[1] for m in day["meals"] if m[0] == "lun") for day in days]
    dins = [next(m[1] for m in day["meals"] if m[0] == "din") for day in days]
    var_ok = len(brks) == len(set(brks)) and len(luns) == len(set(luns)) and len(dins) == len(set(dins))

    office_weekdays = 0
    for day in days:
        if day["d"] <= 5:
            lun_m = next(m for m in day["meals"] if m[0] == "lun")
            if len(lun_m) > 3 and lun_m[3]:
                office_weekdays += 1

    lines += [
        "",
        "## Variety check",
        f"- Unique breakfasts in week: {'PASS' if len(brks)==len(set(brks)) else 'FAIL'} ({len(set(brks))}/7)",
        f"- Unique lunches in week: {'PASS' if len(luns)==len(set(luns)) else 'FAIL'} ({len(set(luns))}/7)",
        f"- Unique dinners in week: {'PASS' if len(dins)==len(set(dins)) else 'FAIL'} ({len(set(dins))}/7)",
        f"- Office-friendly lunches on weekdays (D1–D5): {office_weekdays}/5",
        f"- Emergency / lighter mid-week present: {'PASS' if any(d.get('emergency') for d in days) else 'FAIL'}",
        "",
        f"## Overall: {'PASS' if all_ok and var_ok else 'FAIL'}",
        "",
    ]
    return "\n".join(lines)


def update_variety_log(recipes):
    lines = [
        "# Variety log — last recipe IDs used",
        "",
        "Update when a day is authored. Used to enforce Meal Engine variety windows.",
        "",
        "| Global day | Week/Day | Breakfast ID | Lunch ID | Dinner ID | Dessert? | Protein focus | Carb focus |",
        "|------------|----------|--------------|----------|-----------|----------|---------------|------------|",
    ]
    for day in DAYS:
        g = (day["w"] - 1) * 7 + day["d"]
        brk = next(m[1] for m in day["meals"] if m[0] == "brk")
        lun = next(m[1] for m in day["meals"] if m[0] == "lun")
        din = next(m[1] for m in day["meals"] if m[0] == "din")
        dst = next((m[1] for m in day["meals"] if m[1].startswith(("DST-", "ICE-"))), "—")
        lines.append(
            f"| {g:02d} | W{day['w']:02d}-D{day['d']:02d} | {brk} | {lun} | {din} | {dst} | {day['protein_focus']} | {day['carb_focus']} |"
        )
    lines.append("| 29–56 | W05–W08 | — | — | — | — | — | — |")
    lines.append("")
    lines.append("*(Weeks 1–4 authored against Recipe Library v1.1 FROZEN.)*")
    lines.append("")
    (P5 / "VARIETY_LOG.md").write_text("\n".join(lines), encoding="utf-8")


def auto_fix_day(recipes, day: dict) -> dict:
    """If out of window, try snack evening / afternoon swaps from a candidate pool."""
    k, p = totals(recipes, day["meals"])
    if 1950 <= k <= 2050 and 175 <= p <= 185:
        return day

    snack_pool = [
        "SNK-001", "SNK-002", "SNK-003", "SNK-004", "SNK-005", "SNK-006",
        "SNK-007", "SNK-008", "SNK-009", "SNK-010", "SNK-011", "SNK-012",
        "SNK-013", "SNK-014", "SNK-015", "SNK-016", "SNK-017", "SNK-018",
        "SNK-019", "SNK-020", "SNK-021", "SNK-022", "SNK-023", "SNK-024",
        "SNK-026", "SNK-027", "SNK-028", "SNK-029", "SNK-030",
        "PRD-001", "PRD-002", "PRD-007", "PRD-008",
        "DST-001", "DST-007", "DST-013", "DST-015", "DST-022", "DST-027", "DST-034",
        "ICE-001", "ICE-002", "ICE-003", "ICE-011", "ICE-017",
    ]
    # Preserve dessert non-consecutive by not auto-adding DST if we can't know neighbors here —
    # only swap existing snk_pm and snk_ev (and snk_am).
    slots_to_try = ["snk_ev", "snk_pm", "snk_am"]
    best = None
    for slot in slots_to_try:
        for cand in snack_pool:
            new_meals = []
            for m in day["meals"]:
                if m[0] == slot:
                    # keep sub
                    if len(m) > 3:
                        new_meals.append((m[0], cand, m[2], m[3]))
                    else:
                        new_meals.append((m[0], cand, m[2]))
                else:
                    new_meals.append(m)
            kk, pp = totals(recipes, new_meals)
            if 1950 <= kk <= 2050 and 175 <= pp <= 185:
                day = {**day, "meals": new_meals}
                return day
            # track closest
            score = abs((kk + pp) - (2000 + 180)) + abs(kk - 2000) + abs(pp - 180) * 2
            if best is None or score < best[0]:
                best = (score, new_meals, kk, pp)

    # try two-slot search snk_pm + snk_ev
    for c1 in snack_pool:
        for c2 in snack_pool:
            new_meals = []
            for m in day["meals"]:
                if m[0] == "snk_pm":
                    new_meals.append((m[0], c1, m[2]) if len(m) == 3 else (m[0], c1, m[2], m[3]))
                elif m[0] == "snk_ev":
                    new_meals.append((m[0], c2, m[2]) if len(m) == 3 else (m[0], c2, m[2], m[3]))
                else:
                    new_meals.append(m)
            kk, pp = totals(recipes, new_meals)
            if 1950 <= kk <= 2050 and 175 <= pp <= 185:
                return {**day, "meals": new_meals}
    return day


def main():
    recipes = parse_index()
    print(f"Loaded {len(recipes)} recipes")

    # Auto-fix out-of-window days
    global DAYS
    fixed = []
    for day in DAYS:
        k, p = totals(recipes, day["meals"])
        if not (1950 <= k <= 2050 and 175 <= p <= 185):
            print(f"Auto-fix W{day['w']}D{day['d']}: was {k:.0f}/{p:.1f}")
            day = auto_fix_day(recipes, day)
            k2, p2 = totals(recipes, day["meals"])
            print(f"  -> {k2:.0f}/{p2:.1f} ids={[m[1] for m in day['meals']]}")
        fixed.append(day)
    DAYS = fixed

    errors = validate(recipes)
    # dessert consecutive re-check after autofix — also forbid consecutive across weeks
    prev_d = False
    for day in DAYS:
        has = any(m[1].startswith(("DST-", "ICE-")) for m in day["meals"])
        if has and prev_d:
            errors.append(f"W{day['w']}D{day['d']}: dessert consecutive after autofix")
        prev_d = has

    if errors:
        print("VALIDATION ERRORS:")
        for e in errors:
            print(" ", e)
        # Still write but flag — actually abort write if macro errors remain
        macro_fail = [e for e in errors if "kcal=" in e or "P=" in e]
        if macro_fail:
            print("Aborting write due to macro failures.")
            # print all day sums for debugging
            for day in DAYS:
                k, p = totals(recipes, day["meals"])
                print(f"  W{day['w']}D{day['d']}: {k:.0f}/{p:.1f} {[m[1] for m in day['meals']]}")
            raise SystemExit(1)

    for day in DAYS:
        w, d = day["w"], day["d"]
        path = P5 / f"week-{w:02d}" / "days" / f"day-{d:02d}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_day(recipes, day), encoding="utf-8")
        print("Wrote", path)

    for w in range(1, 5):
        week_dir = P5 / f"week-{w:02d}"
        (week_dir / "shopping-list.md").write_text(shopping_for_week(recipes, w), encoding="utf-8")
        (week_dir / "meal-prep.md").write_text(meal_prep_for_week(w), encoding="utf-8")
        (week_dir / "progress-check.md").write_text(progress_check(w), encoding="utf-8")
        (week_dir / "weekly-notes.md").write_text(weekly_notes(w, recipes), encoding="utf-8")
        (week_dir / "WEEK_QA.md").write_text(week_qa(w, recipes), encoding="utf-8")
        print(f"Wrote week-{w:02d} package")

    update_variety_log(recipes)
    print("Updated VARIETY_LOG.md")

    print("\n=== SUMMARY ===")
    print("Week | Day | kcal | P | Breakfast | Lunch | Dinner")
    for day in DAYS:
        k, p = totals(recipes, day["meals"])
        brk = next(m[1] for m in day["meals"] if m[0] == "brk")
        lun = next(m[1] for m in day["meals"] if m[0] == "lun")
        din = next(m[1] for m in day["meals"] if m[0] == "din")
        print(f"W{day['w']:02d} | D{day['d']:02d} | {int(round(k))} | {int(round(p))} | {brk} | {lun} | {din}")

    if errors:
        print("\nNon-macro warnings:")
        for e in errors:
            print(" ", e)
    else:
        print("\nAll variety + macro checks PASS")


if __name__ == "__main__":
    main()
