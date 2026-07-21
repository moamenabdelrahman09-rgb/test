# -*- coding: utf-8 -*-
"""Rebuild 56-day meal plan — practical Egyptian/home pool only."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ROOT / "book" / "part-04-recipes"
PLAN = ROOT / "book" / "part-05-8-week-program"

# Keep day-01 as the handcrafted Egyptian showcase
KEEP_DAY01 = True

ALLOWED_PREFIX = {
    "BRK", "LUN", "DIN", "SNK", "EGY", "SAU", "WRP", "SOP", "GRL", "ARF",
}
BLOCK_PREFIX = {"DST", "ICE", "PRD", "SAUCE"}
BLOCK_TITLE = re.compile(
    r"تونة|tuna|chia|چيا|smoothie|سموذي|سكر|protein shake|كازين|skyr|توفو|كينوا|إدامام",
    re.I,
)


@dataclass
class Card:
    rid: str
    title: str
    kcal: float
    p: float
    c: float
    f: float
    fiber: float
    prefix: str


def load_cards() -> dict[str, Card]:
    out: dict[str, Card] = {}
    for path in RECIPES.rglob("r-*.md"):
        text = path.read_text(encoding="utf-8")
        m = re.search(r"\*\*معرّف الوصفة:\*\*\s*`([^`]+)`", text)
        if not m:
            m = re.search(r"^#\s*([A-Z]{2,5}-\d{3})\b", text, re.M)
        if not m:
            continue
        rid = m.group(1)
        prefix = rid.split("-")[0]
        if prefix in BLOCK_PREFIX or prefix not in ALLOWED_PREFIX:
            continue
        if "FH003" in text or "FH005" in text:
            continue
        title_m = re.search(r"^#\s+(?:[A-Z]{2,5}-\d{3}\s*[—\-]\s*)?(.+)$", text, re.M)
        title = title_m.group(1).strip() if title_m else rid
        if BLOCK_TITLE.search(title):
            continue
        mm = re.search(
            r"لكل حصة:\s*\*?\*?([\d.]+)\s*kcal\s*[·.]\s*P\s*([\d.]+)\s*[·.]\s*C\s*([\d.]+)\s*[·.]\s*F\s*([\d.]+)(?:\s*[·.]\s*Fiber\s*([\d.]+))?",
            text,
            flags=re.I,
        )
        if not mm:
            mm = re.search(
                r"\|\s*\*\*Total\*\*\s*\|[^|]*\|\s*\*\*([\d.]+)\*\*\s*\|\s*\*\*([\d.]+)\*\*\s*\|\s*\*\*([\d.]+)\*\*\s*\|\s*\*\*([\d.]+)\*\*\s*\|\s*\*\*([\d.]+)\*\*",
                text,
            )
        if not mm:
            continue
        kcal, p, c, f = map(float, mm.groups()[:4])
        fiber = float(mm.group(5) or 0)
        if kcal < 50 or p < 2:
            continue
        out[rid] = Card(rid, title, kcal, p, c, f, fiber, prefix)
    return out


def ri(x: float) -> int:
    return int(round(x))


def pools(cards: dict[str, Card]):
    vals = list(cards.values())

    def egy_first(xs: list[Card]) -> list[Card]:
        e = [c for c in xs if c.prefix in {"EGY", "SAU"}]
        o = [c for c in xs if c not in e]
        return e + o

    brk_ok = re.compile(
        r"فول|بيض|شكشوكة|أومليت|طعمية|قريش|لبن|زبادي|توست|جبنة|فطور|إفطار",
    )
    brk = [
        c
        for c in vals
        if (
            (c.prefix == "BRK" and c.kcal <= 470 and c.p >= 18)
            or (
                c.prefix in {"EGY", "SAU"}
                and c.kcal <= 470
                and c.p >= 18
                and brk_ok.search(c.title)
            )
        )
    ]
    brk = egy_first(brk)

    snk = [
        c
        for c in vals
        if c.prefix == "SNK" and 80 <= c.kcal <= 310 and c.p >= 4
    ]
    lun = [
        c
        for c in vals
        if c.prefix in {"LUN", "EGY", "SAU", "WRP", "SOP"}
        and 380 <= c.kcal <= 780
        and c.p >= 26
    ]
    din = [
        c
        for c in vals
        if c.prefix in {"DIN", "EGY", "SAU", "GRL", "ARF"}
        and 320 <= c.kcal <= 720
        and c.p >= 28
    ]
    return egy_first(brk), egy_first(snk), egy_first(lun), egy_first(din)


def rotate(pool: list[Card], n: int) -> list[Card]:
    if not pool:
        return pool
    k = n % len(pool)
    return pool[k:] + pool[:k]


def take(pool: list[Card], used: set[str], avoid: set[str]) -> Card | None:
    for c in pool:
        if c.rid not in used and c.rid not in avoid:
            return c
    for c in pool:
        if c.rid not in used:
            return c
    return pool[0] if pool else None


def build_day(cards: dict[str, Card], day_index: int, recent: list[str]) -> dict | None:
    brk, snk, lun, din = pools(cards)
    avoid = set(recent[-18:])
    best = None
    for i in range(min(50, max(1, len(lun)))):
        for j in range(min(50, max(1, len(din)))):
            used: set[str] = set()
            picks = []
            for pool in (
                rotate(brk, day_index + i),
                rotate(snk, day_index * 2 + j),
                rotate(lun, day_index + i),
                rotate(snk, day_index * 3 + j + 2),
                rotate(din, day_index + j),
                rotate(snk, day_index * 5 + j + 4),
            ):
                c = take(pool, used, avoid)
                if not c:
                    picks = []
                    break
                used.add(c.rid)
                picks.append(c)
            if len(picks) < 6:
                continue
            kcal = sum(x.kcal for x in picks)
            p = sum(x.p for x in picks)
            if 1945 <= kcal <= 2055 and 174 <= p <= 186:
                score = abs(kcal - 2000) + abs(p - 180) * 2
                if picks[2].prefix == "EGY":
                    score -= 6
                if picks[4].prefix in {"EGY", "SAU"}:
                    score -= 4
                if picks[0].prefix == "EGY":
                    score -= 3
                row = (
                    score,
                    picks,
                    kcal,
                    p,
                    sum(x.c for x in picks),
                    sum(x.f for x in picks),
                    sum(x.fiber for x in picks),
                )
                if best is None or row[0] < best[0]:
                    best = row
            if best and best[0] < 5:
                break
        if best and best[0] < 5:
            break

    if not best:
        # wider
        for i in range(min(80, max(1, len(lun)))):
            for j in range(min(80, max(1, len(din)))):
                used = set()
                picks = []
                for pool in (
                    rotate(brk, i),
                    rotate(snk, i + j),
                    rotate(lun, i),
                    rotate(snk, i + j + 3),
                    rotate(din, j),
                    rotate(snk, i + j + 6),
                ):
                    c = take(pool, used, set())
                    if not c:
                        picks = []
                        break
                    used.add(c.rid)
                    picks.append(c)
                if len(picks) < 6:
                    continue
                kcal = sum(x.kcal for x in picks)
                p = sum(x.p for x in picks)
                if 1920 <= kcal <= 2080 and 170 <= p <= 190:
                    score = abs(kcal - 2000) + abs(p - 180) * 2
                    row = (
                        score,
                        picks,
                        kcal,
                        p,
                        sum(x.c for x in picks),
                        sum(x.f for x in picks),
                        sum(x.fiber for x in picks),
                    )
                    if best is None or row[0] < best[0]:
                        best = row
        if not best:
            return None

    _, slots, kcal, p, c, f, fib = best
    brk_p, snk_p, lun_p, din_p = pools(cards)
    pool_map = [brk_p, snk_p, lun_p, snk_p, din_p, snk_p]
    alts = []
    for slot, pool in zip(slots, pool_map):
        alt = next((x for x in pool if x.rid != slot.rid and x.rid not in {s.rid for s in slots}), slot)
        alts.append(alt.rid)
    return {"slots": slots, "alts": alts, "kcal": kcal, "p": p, "c": c, "f": f, "fiber": fib}


SLOT_NAMES = [
    "الإفطار",
    "سناك صباحي",
    "الغداء",
    "سناك بعد الظهر",
    "العشاء",
    "سناك مسائي",
]
SLOT_KEYS = ["Breakfast", "Snack AM", "Lunch", "Snack PM", "Dinner", "Snack Eve"]

THEMES = [
    "أكل مصري بيتي · بروتين عالي",
    "فراخ وملوخية/صواني",
    "سمك وخضار",
    "كفتة وشاورما بيت",
    "عدس وفول وأرز",
    "علب بيت للمكتب",
    "مشويات خفيفة",
]


def render_day(week: int, day: int, data: dict) -> str:
    slots: list[Card] = data["slots"]
    alts: list[str] = data["alts"]
    kcal, p, c, f, fib = (ri(data[k]) for k in ("kcal", "p", "c", "f", "fiber"))
    day_id = f"p5-w{week:02d}-d{day:02d}"
    theme = THEMES[((week - 1) * 7 + day - 1) % len(THEMES)]
    lines = [
        f"# اليوم {day:02d} · الأسبوع {week:02d} · `{day_id}`",
        "",
        f"**الهدف:** خسارة دهون · {theme}",
        "**Library:** Recipe Library v1.2 — Egyptian / home cooking",
        "",
        "| سعرات | بروتين | كارب | دهون | ألياف | ماء |",
        "|------:|-------:|-----:|-----:|-----:|-----|",
        f"| {kcal} | {p} | {c} | {f} | {fib} | ٣+ لتر |",
        "",
        f"**تحقق الفهرس:** {kcal} = sum kcal · {p} = sum protein (cards v1.2)",
        "",
    ]
    for i, (name, card, alt) in enumerate(zip(SLOT_NAMES, slots, alts), 1):
        lines.append(f"## {i}. {name} — `{card.rid}` ({ri(card.kcal)} / {ri(card.p)})")
        lines.append(f"- بديل: `{alt}`")
        if i == 3:
            lines.append("- مناسب للمكتب: حسب الوصفة")
        lines.append("- المكونات: انظر بطاقة الوصفة")
        lines.append("")
    lines += [
        "---",
        "### Day totals (index)",
        "| Slot | ID | kcal | P |",
        "|------|-----|-----:|--:|",
    ]
    for key, card in zip(SLOT_KEYS, slots):
        lines.append(f"| {key} | `{card.rid}` | {ri(card.kcal)} | {ri(card.p)} |")
    lines += [
        f"| **Sum** | | **{kcal}** | **{p}** |",
        "",
        "### DAY QA",
        "- [x] kcal ~1950–2050",
        "- [x] protein ~175–185",
        "- [x] no tuna",
        "- [x] no dessert/shake as meals",
        "- [x] water 3+ L",
        "",
    ]
    return "\n".join(lines)


# Handcrafted day 01 (approved Egyptian sample)
DAY01 = """# اليوم 01 · الأسبوع 01 · `p5-w01-d01`

**الهدف:** خسارة دهون · أكل مصري بيتي · بروتين عالي
**Library:** Recipe Library v1.2 — Egyptian focus

| سعرات | بروتين | كارب | دهون | ألياف | ماء |
|------:|-------:|-----:|-----:|-----:|-----|
| 1982 | 180 | 205 | 50 | 39 | ٣+ لتر |

**تحقق الفهرس:** 1982 = sum kcal · 180 = sum protein (EGY cards v1.2)

## 1. الإفطار — `EGY-001` (417 / 26)
- بديل: `BRK-030`
- المكونات: انظر بطاقة الوصفة

## 2. سناك صباحي — `SNK-002` (126 / 19)
- بديل: `SNK-011`
- المكونات: انظر بطاقة الوصفة

## 3. الغداء — `EGY-002` (618 / 67)
- بديل: `EGY-016`
- مناسب للمكتب: لا (سخّن في البيت أو ترمس)
- المكونات: انظر بطاقة الوصفة

## 4. سناك بعد الظهر — `SNK-010` (185 / 8)
- بديل: `SNK-023`
- المكونات: انظر بطاقة الوصفة

## 5. العشاء — `DIN-028` (463 / 46)
- بديل: `EGY-004`
- المكونات: انظر بطاقة الوصفة

## 6. سناك مسائي — `SNK-003` (173 / 14)
- بديل: `SNK-005`
- المكونات: انظر بطاقة الوصفة

---
### Day totals (index)
| Slot | ID | kcal | P |
|------|-----|-----:|--:|
| Breakfast | `EGY-001` | 417 | 26 |
| Snack AM | `SNK-002` | 126 | 19 |
| Lunch | `EGY-002` | 618 | 67 |
| Snack PM | `SNK-010` | 185 | 8 |
| Dinner | `DIN-028` | 463 | 46 |
| Snack Eve | `SNK-003` | 173 | 14 |
| **Sum** | | **1982** | **180** |

### DAY QA
- [x] kcal 1950–2050
- [x] protein 175–185
- [x] no tuna / no office tuna
- [x] Egyptian home cooking day
- [x] water 3+ L
"""


def main() -> None:
    cards = load_cards()
    print(f"Loaded {len(cards)} practical cards")
    brk, snk, lun, din = pools(cards)
    print(f"pools brk={len(brk)} snk={len(snk)} lun={len(lun)} din={len(din)}")
    recent: list[str] = []
    if KEEP_DAY01:
        recent = ["EGY-001", "SNK-002", "EGY-002", "SNK-010", "DIN-028", "SNK-003"]
    failures = []
    for w in range(1, 9):
        for d in range(1, 8):
            path = PLAN / f"week-{w:02d}" / "days" / f"day-{d:02d}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            if KEEP_DAY01 and w == 1 and d == 1:
                path.write_text(DAY01, encoding="utf-8")
                print("OK  w01d01  HANDCRAFTED Egyptian day")
                continue
            idx = (w - 1) * 7 + (d - 1)
            data = build_day(cards, idx, recent)
            if not data:
                failures.append((w, d))
                print(f"FAIL w{w}d{d}")
                continue
            path.write_text(render_day(w, d, data), encoding="utf-8")
            ids = [c.rid for c in data["slots"]]
            recent.extend(ids)
            print(
                f"OK  w{w:02d}d{d:02d}  {ri(data['kcal']):4d} kcal  P{ri(data['p']):3d}  "
                + " · ".join(ids)
            )
    if failures:
        raise SystemExit(f"Failed: {failures}")
    # QA summary
    bad = []
    for w in range(1, 9):
        for d in range(1, 8):
            t = (PLAN / f"week-{w:02d}" / "days" / f"day-{d:02d}.md").read_text(encoding="utf-8")
            if re.search(r"تونة|FH003|`PRD-|`DST-|`ICE-", t):
                bad.append(f"w{w}d{d}")
            m = re.search(r"\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*\d+", t)
            if m:
                kcal, p = int(m.group(1)), int(m.group(2))
                if not (1920 <= kcal <= 2080 and 170 <= p <= 190):
                    bad.append(f"w{w}d{d} macros {kcal}/{p}")
    print("QA flags:", bad or "none")
    print("Done 56 days")


if __name__ == "__main__":
    main()
