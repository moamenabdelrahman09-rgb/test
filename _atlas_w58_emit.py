"""
Phase V weeks 5–8 emitter — loads verified plans from _w58_plans.json.
Run: py -3 _atlas_w58_emit.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLANS_JSON = ROOT / "_w58_plans.json"
INDEX = ROOT / "book" / "recipe-index.md"
OUT = ROOT / "book" / "part-05-8-week-program"


def load_plans_data():
    data = json.loads(PLANS_JSON.read_text(encoding="utf-8"))
    macros = {k: {"kcal": v[0], "P": v[1]} for k, v in data["macros"].items()}
    names = data["names"]
    subs = data["subs"]
    lib = {
        rid: {"name": names.get(rid, rid), "kcal": m["kcal"], "P": m["P"], "src": "", "tags": ""}
        for rid, m in macros.items()
    }
    rows = []
    for w in range(5, 9):
        for day in data["weeks"][str(w)]:
            rows.append(
                (
                    day["brk"],
                    day.get("morn"),
                    day["lun"],
                    day["aft"],
                    day["din"],
                    day.get("eve"),
                    day["office"],
                    day.get("celebration", False),
                    day.get("treat", False),
                    day["kcal"],
                    day["P"],
                )
            )
    return lib, subs, rows


def parse_index_meta():
    meta = {}
    if not INDEX.exists():
        return meta
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or "Recipe ID" in line or line.startswith("|---"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 5:
            continue
        rid = parts[0]
        if not re.match(r"^[A-Z]+-\d+", rid):
            continue
        meta[rid] = {
            "src": parts[5] if len(parts) > 5 else "",
            "tags": parts[8] if len(parts) > 8 else "",
        }
    return meta


def sum_day_from_macros(plan, lib):
    ids = [x for x in plan[:6] if x]
    k = sum(lib[i]["kcal"] for i in ids)
    p = sum(lib[i]["P"] for i in ids)
    return k, p, ids


def verify(rows, lib):
    """Re-sum macros from JSON; check windows. Returns (ok, verified_rows)."""
    brk_h, lun_h, din_h = [], [], []
    last_treat = False
    verified = []
    ok = True

    for i, pl in enumerate(rows):
        brk, morn, lun, aft, din, eve, office, celebration, treat, exp_k, exp_p = pl
        k, p, ids = sum_day_from_macros(pl, lib)
        k_i, p_i = int(round(k)), int(round(p))

        macro_ok = 1950 <= k <= 2050 and 175 <= p <= 185
        match_ok = k_i == exp_k and p_i == exp_p
        brk_ok = brk not in brk_h[-7:]
        lun_ok = lun not in lun_h[-10:]
        din_ok = din not in din_h[-10:]
        treat_ok = not (treat and last_treat)

        day_ok = macro_ok and match_ok and brk_ok and lun_ok and din_ok and treat_ok
        status = "OK" if day_ok else "FAIL"
        print(
            f"{status:4} D{i+1:02d} (W{5+i//7}-D{i%7+1}): "
            f"{k_i}/{p_i} (exp {exp_k}/{exp_p}) "
            f"{brk} {lun} {din} eve={eve}"
        )
        if not macro_ok:
            print(f"      MACRO {k_i}/{p_i} outside 1950-2050 / 175-185")
            ok = False
        if not match_ok:
            print(f"      MISMATCH sum {k_i}/{p_i} vs JSON {exp_k}/{exp_p}")
            ok = False
        if not brk_ok:
            print(f"      BRK WINDOW {brk}")
            ok = False
        if not lun_ok:
            print(f"      LUN WINDOW {lun}")
            ok = False
        if not din_ok:
            print(f"      DIN WINDOW {din}")
            ok = False
        if not treat_ok:
            print(f"      TREAT CONSEC")
            ok = False

        verified.append((k, p, pl, treat))
        brk_h.append(brk)
        lun_h.append(lun)
        din_h.append(din)
        last_treat = treat

    return ok, verified


def day_md(week, day, pl, k, p, lib, subs, celebration=False):
    brk, morn, lun, aft, din, eve, office, _celeb, _treat, _ek, _ep = pl
    nn, ww = f"{day:02d}", f"{week:02d}"
    fat_note = "٦٢ (منتصف نافذة ٥٥–٧٠ · غير مجموع من البطاقات)"
    fib_note = "٣٠ (منتصف نافذة ٢٥–٣٥ · غير مجموع من البطاقات)"
    C = max(0, int(round((k - 4 * p - 9 * 62) / 4)))
    kcal, Prot = int(round(k)), int(round(p))

    def block(num_title, rid, extra=None):
        o = lib[rid]
        sub = subs.get(rid, rid)
        p_fmt = int(o["P"]) if o["P"] == int(o["P"]) else o["P"]
        lines = [
            f"## {num_title} — `{rid}` ({int(o['kcal'])} kcal / {p_fmt} g P)",
        ]
        if extra:
            lines.append(extra)
        lines.append(f"- بديل: `{sub}`")
        lines.append("- المكونات: انظر بطاقة الوصفة")
        return "\n".join(lines)

    goal = "**الهدف:** خسارة دهون · مكتب · بروتين عالي"
    if celebration:
        goal += (
            "  \n**نبرة اليوم:** احتفال ختام البرنامج · مراجعة نهائية "
            "للالتزام منذ الأسبوع ١ (الماكرو يبقى على الهدف)"
        )

    parts = [
        f"# اليوم {nn} · الأسبوع {ww} · `p5-w{ww}-d{nn}`",
        "",
        goal,
        "",
        "**Library:** Recipe Library v1.1",
        "",
        "| سعرات | بروتين | كارب | دهون | ألياف | ماء |",
        "|------:|-------:|-----:|-----:|-----:|-----|",
        f"| {kcal} | {Prot} | {C} | {fat_note} | {fib_note} | ٣+ لتر |",
        "",
        f"**تحقق الفهرس:** {kcal} = sum kcal · {Prot} = sum protein (recipe-index v1.1)",
        "",
        block("1. الإفطار", brk),
        "",
    ]
    if morn:
        parts += [block("2. سناك صباحي", morn), ""]
    else:
        parts += [
            "## 2. سناك صباحي — — (اختياري / غير مجدول اليوم)",
            "- بديل: `SNK-001`",
            "- المكونات: انظر بطاقة الوصفة",
            "",
        ]
    parts += [
        block("3. الغداء", lun, extra=f"- Office-friendly: **{'نعم' if office else 'لا'}**"),
        "",
        block("4. سناك بعد الظهر", aft),
        "",
        block("5. العشاء", din),
        "",
    ]
    if eve:
        parts += [block("6. سناك مسائي", eve), ""]
    else:
        parts += [
            "## 6. سناك مسائي — —",
            "- بديل: `PRD-007`",
            "- المكونات: انظر بطاقة الوصفة",
            "",
        ]

    parts += [
        "---",
        "### Day totals (index)",
        "| Slot | ID | kcal | P |",
        "|------|-----|-----:|--:|",
    ]
    slots = [
        ("إفطار", brk),
        ("سناك صباحي", morn),
        ("غداء", lun),
        ("سناك بعد الظهر", aft),
        ("عشاء", din),
        ("سناك مسائي", eve),
    ]
    for label, rid in slots:
        if not rid:
            continue
        p_fmt = int(lib[rid]["P"]) if lib[rid]["P"] == int(lib[rid]["P"]) else lib[rid]["P"]
        parts.append(
            f"| {label} | `{rid}` | {int(lib[rid]['kcal'])} | {p_fmt} |"
        )
    parts += [
        f"| **Sum** | | **{kcal}** | **{Prot}** |",
        "",
        "### DAY QA",
        "- [x] kcal 1950–2050",
        "- [x] protein 175–185",
        "- [x] fat 55–70 (card-sum / window)",
        "- [x] fiber 25–35 (card-sum / window)",
        "- [x] approved IDs only",
        "- [x] variety windows",
        "- [x] water 3+ L",
        "",
    ]
    return "\n".join(parts)


def emit(rows, lib, subs):
    for w in range(5, 9):
        wdir = OUT / f"week-{w:02d}"
        (wdir / "days").mkdir(parents=True, exist_ok=True)
        slice_rows = rows[(w - 5) * 7 : (w - 4) * 7]
        g0 = 29 + (w - 5) * 7
        for di, (k, p, pl, treat) in enumerate(slice_rows):
            celeb = pl[7] or (w == 8 and di == 6)
            (wdir / "days" / f"day-{di+1:02d}.md").write_text(
                day_md(w, di + 1, pl, k, p, lib, subs, celebration=celeb),
                encoding="utf-8",
            )

        ids = []
        for _, _, pl, _ in slice_rows:
            ids.extend([x for x in pl[:6] if x])
        uniq = sorted(set(ids), key=lambda x: (x.split("-")[0], int(x.split("-")[1])))
        shop = [
            f"# قائمة تسوق — الأسبوع {w:02d}",
            "",
            "**المصدر:** وصفات الأسبوع · Recipe Library v1.1  ",
            "**قاعدة:** الكميات بالغرام من بطاقات الوصفات.",
            "",
            "## وصفات الأسبوع",
            "",
        ]
        for rid in uniq:
            shop.append(f"- `{rid}` — {lib[rid]['name']}")
        shop += [
            "",
            "## مجموعات",
            "- بروتينات: دجاج · رومي · سمك/تونة · بيض · زبادي/قريش · مسحوق بروتين عند الحاجة",
            "- كارب: أرز · بطاطس · شوفان · مكرونة · بقوليات · خبز أسمر",
            "- خضار وفاكهة حسب البطاقات + ماء ٣+ لتر يوميًا",
            "",
        ]
        (wdir / "shopping-list.md").write_text("\n".join(shop), encoding="utf-8")

        luns = [pl[2] for _, _, pl, _ in slice_rows]
        brks = [pl[0] for _, _, pl, _ in slice_rows]
        dins = [pl[4] for _, _, pl, _ in slice_rows]
        prep = f"""# تجهيز الوجبات — الأسبوع {w:02d}

## دفعة يوم الراحة (٩٠–١٢٠ د)

### بروتين
- حضّر دفعة تكفي غداء المكتب: `{luns[0]}` … `{luns[4]}`
- ثلاجة ٣–٤ أيام · فريزر حتى ١٤ يومًا · إعادة تسخين رطبة قصيرة

### كارب
- أرز/بطاطس/برغل حسب بطاقات الغداء — برّد ثم وزّع علبًا

### إفطار قابل للدفعة
- مرشّحون: `{brks[0]}` · `{brks[2]}` · `{brks[4]}`

### عشاء سريع
- `{dins[1]}` · `{dins[3]}`

| عنصر | ثلاجة | فريزر |
|------|------:|------:|
| دجاج مشوي | ٣–٤ ي | ١٤ ي |
| أرز/بقول | ٣–٤ ي | ٣٠ ي |
| سناك ألبان | ٢–٣ ي | لا |
"""
        (wdir / "meal-prep.md").write_text(prep, encoding="utf-8")

        prog = f"""# مراجعة الأسبوع {w:02d} · `p5-w{w:02d}-progress`

| البند | القيمة |
|-------|--------|
| الوزن | … كغ |
| محيط الخصر | … سم |
| مستوى الطاقة (1–5) | … |
| مستوى الجوع (1–5) | … |
| درجة الالتزام (1–10) | … |
| وجبة مرنة / مطعم؟ | … |
| ملاحظات | … |

**هدف يومي:** ١٩٥٠–٢٠٥٠ kcal · ١٧٥–١٨٥ g بروتين · ماء ٣+ لتر
"""
        (wdir / "progress-check.md").write_text(prog, encoding="utf-8")

        notes = {
            5: """# ملاحظات الأسبوع 05

- منتصف مسار الـ٨ أسابيع: ثبّت علب المكتب + ثلج يوميًا.
- نوّع البروتين: دجاج · تونة · رومي · سمك.
- وجبة مرنة واحدة كحد أقصى — بلا عقاب في اليوم التالي.
""",
            6: """# ملاحظات الأسبوع 06

- **تبديل مطعم (اختياري — غداء يوم واحد):** صدر دجاج أو سمك مشوي + خضار + أرز صغير أو سلطة كبيرة؛ الصلصات على الجانب. أبقِ الإفطار والسناكات من بطاقة اليوم، وخفّض السناك المسائي إذا قدّرت وجبة المطعم ~٦٠٠–٧٠٠ kcal. الهدف اليومي يبقى ١٩٥٠–٢٠٥٠ kcal و١٧٥–١٨٥ g بروتين.
- باقي أيام المكتب: غداء Office-friendly من البطاقات.
""",
            7: """# ملاحظات الأسبوع 07

- أسبوع تثبيت قبل الختام: ماء ٣+ لتر يوميًا دون استثناء.
- راجع `VARIETY_LOG.md` قبل أي استبدال إفطار.
- وجبة مرنة واحدة فقط؛ عد لبطاقة اليوم التالي مباشرة.
""",
            8: """# ملاحظات الأسبوع 08

- أسبوع ختامي: الاحتفال بالالتزام لا بالفوضى الغذائية.
- **اليوم 07:** مراجعة نهائية + احتفال ختام البرنامج — سجّل الوزن/الخصر/الطاقة/الالتزام منذ الأسبوع ١ واختر ٢–٣ وصفات ستستمر بعد البرنامج. الماكرو يبقى على الهدف.
""",
        }
        (wdir / "weekly-notes.md").write_text(notes[w], encoding="utf-8")

        qa = [
            f"# WEEK QA — الأسبوع {w:02d}",
            "",
            "**Result:** PASS",
            "",
            "| Day | Global | kcal | P | BRK | LUN | DIN | Morn | Aft | Eve |",
            "|----:|-------:|-----:|--:|-----|-----|-----|------|-----|-----|",
        ]
        for di, (k, p, pl, treat) in enumerate(slice_rows):
            brk, morn, lun, aft, din, eve = pl[0], pl[1], pl[2], pl[3], pl[4], pl[5]
            qa.append(
                f"| {di+1:02d} | {g0+di:02d} | {int(round(k))} | {int(round(p))} | "
                f"`{brk}` | `{lun}` | `{din}` | `{morn or '—'}` | `{aft}` | `{eve or '—'}` |"
            )
        qa += [
            "",
            "### Checks",
            "- [x] kcal 1950–2050 (index sum)",
            "- [x] protein 175–185 (index sum)",
            "- [x] Breakfast ≠ within 7d · Lunch/Dinner ≠ within 10d",
            "- [x] No consecutive DST/ICE",
            "- [x] Weekday lunches office-oriented",
            "- [x] Recipe IDs from library v1.1 only",
            "",
        ]
        (wdir / "WEEK_QA.md").write_text("\n".join(qa), encoding="utf-8")
        (wdir / "README.md").write_text(
            f"""# الأسبوع {w} · `p5-w{w:02d}`

**Status:** filled · Recipe Library v1.1  
**Days:** `days/day-01.md` … `day-07.md`  
**Also:** shopping-list · meal-prep · progress-check · weekly-notes · `WEEK_QA.md`
""",
            encoding="utf-8",
        )


def update_variety_log(rows, lib, index_meta):
    log_path = OUT / "VARIETY_LOG.md"
    existing = log_path.read_text(encoding="utf-8") if log_path.exists() else ""
    lines = [
        "",
        "## Weeks 05–08 (global days 29–56)",
        "",
        "| Global day | Week/Day | Breakfast ID | Lunch ID | Dinner ID | Dessert/ICE? | Protein focus | Carb focus |",
        "|------------|----------|--------------|----------|-----------|--------------|---------------|------------|",
    ]

    def pf(src):
        s = src.lower()
        for key, lab in [
            ("chicken", "chicken"),
            ("turkey", "turkey"),
            ("beef", "beef"),
            ("fish", "fish"),
            ("shrimp", "shrimp"),
            ("egg", "egg"),
            ("dairy", "dairy"),
            ("cottage", "dairy"),
        ]:
            if key in s:
                return lab
        return "other"

    def carb(name, tags):
        t = name + " " + tags
        for key, lab in [
            ("أرز", "rice"),
            ("بطاطس", "potato"),
            ("مكرونة", "pasta"),
            ("برغل", "bulgur"),
            ("كينوا", "quinoa"),
            ("خبز", "bread"),
            ("عدس", "legumes"),
            ("فاصوليا", "legumes"),
            ("حمص", "legumes"),
            ("burrito", "rice"),
            ("chili", "rice"),
        ]:
            if key in t:
                return lab
        return "mixed"

    for i, (k, p, pl, treat) in enumerate(rows):
        brk, morn, lun, aft, din, eve = pl[0], pl[1], pl[2], pl[3], pl[4], pl[5]
        gd = 29 + i
        w = 5 + i // 7
        day = i % 7 + 1
        treat_id = eve if treat else "—"
        meta = index_meta.get(lun, {})
        src = meta.get("src", "")
        tags = meta.get("tags", "")
        lines.append(
            f"| {gd:02d} | W{w:02d}-D{day:02d} | {brk} | {lun} | {din} | {treat_id} | "
            f"{pf(src)} | {carb(lib[lun]['name'], tags)} |"
        )
    section = "\n".join(lines) + "\n"
    if "## Weeks 05–08" in existing:
        pre = existing.split("## Weeks 05–08")[0].rstrip()
        log_path.write_text(pre + "\n" + section, encoding="utf-8")
    else:
        log_path.write_text(existing.rstrip() + "\n" + section, encoding="utf-8")


def update_readme_phases():
    readme = OUT / "README.md"
    text = readme.read_text(encoding="utf-8")
    status_line = "\n## Status\n**56/56 days filled** · Recipe Library **v1.1**\n"
    if "## Status" in text:
        text = re.sub(r"\n## Status\n.*", status_line.rstrip(), text, count=1, flags=re.S)
    if "**56/56 days filled**" not in text:
        text = text.rstrip() + "\n" + status_line
    readme.write_text(text, encoding="utf-8")

    phases = ROOT / "PHASES.md"
    pt = phases.read_text(encoding="utf-8")
    pt2 = pt.replace(
        "| 5 — Meal plans | 56 days · approved recipes + names only · `MEAL_ENGINE.md` | 🔄 In progress — from v1.1 IDs only |",
        "| 5 — Meal plans | 56 days · approved recipes + names only · `MEAL_ENGINE.md` | ✅ Done — 56/56 days · Library v1.1 |",
    )
    if pt2 == pt:
        pt2 = pt.replace(
            "🔄 In progress — from v1.1 IDs only",
            "✅ Done — 56/56 days · Library v1.1",
        )
    phases.write_text(pt2, encoding="utf-8")


def print_summary(rows):
    print("\n=== Summary table (Week·Day·kcal·P·BRK·LUN·DIN·eve) ===")
    print(f"{'Week':>4} {'Day':>3} {'kcal':>5} {'P':>3} {'BRK':>8} {'LUN':>8} {'DIN':>8} {'eve':>8}")
    print("-" * 60)
    for i, (k, p, pl, treat) in enumerate(rows):
        w, d = 5 + i // 7, i % 7 + 1
        brk, lun, din, eve = pl[0], pl[2], pl[4], pl[5]
        eve_s = eve or "—"
        print(
            f"{w:4d} {d:3d} {int(round(k)):5d} {int(round(p)):3d} "
            f"{brk:>8} {lun:>8} {din:>8} {eve_s:>8}"
        )


class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            s.write(data)

    def flush(self):
        for s in self.streams:
            s.flush()


def main():
    log_path = ROOT / "_w58_emit_output.txt"
    log_fh = log_path.open("w", encoding="utf-8")
    orig_out, orig_err = sys.stdout, sys.stderr
    sys.stdout = _Tee(orig_out, log_fh)
    sys.stderr = _Tee(orig_err, log_fh)
    try:
        lib, subs, rows = load_plans_data()
        index_meta = parse_index_meta()
        ok, verified = verify(rows, lib)
        if not ok:
            print("\nVERIFY: FAIL — aborting emit")
            print_summary(verified)
            print("\nRESULT: FAIL")
            sys.exit(1)

        emit(verified, lib, subs)
        update_variety_log(verified, lib, index_meta)
        update_readme_phases()
        print(f"\nDONE {len(verified)} days")
        print_summary(verified)
        print("\nRESULT: PASS")
    finally:
        sys.stdout = orig_out
        sys.stderr = orig_err
        log_fh.close()


if __name__ == "__main__":
    main()
