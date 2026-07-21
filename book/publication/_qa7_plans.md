# QA7 — Phase V Meal Plans + Scientific Consistency

**Date:** 2026-07-15  
**Scope:** `book/part-05-8-week-program` (56 days) · `MEAL_ENGINE.md` · ch.08 `08-calories-macros` · `recipe-index.md` v1.1  
**Mode:** Read-only except this file  
**Snapshot note:** Day files for weeks 05–08 appear mid-rewrite relative to frozen QA artifacts; findings reflect the tree as read during this audit.

---

## Verdict: **FAIL** (publication blockers)

| Area | Result | Top severity |
|------|--------|--------------|
| 1. PHASE5_VALIDATION vs live days | **Stale / not reconfirmable** | Critical |
| 2. Variety (VARIETY_LOG artifact) | PASS on log rules | — |
| 2b. Variety (live day files W05–08) | Log desynced; dessert rule OK on sampled pattern | Major (desync) |
| 3. Office-friendly lunches | Present all 8 weeks | Minor (W02–04 coverage) |
| 4. Fat / Fiber card-sum | Systematically mid-window placeholders | Major |
| 5. Scientific targets (~2000 / ~180) | MATCH engine + ch.08 | — |
| 6. Shopping lists (8 files exist) | Exist; W05–08 IDs **stale vs days** | Critical |

---

## 1. PHASE5_VALIDATION.md PASS — spot-check

**Document claims:** Verdict **PASS** · 56/56 · window 1950–2050 kcal · 175–185 g P · index match after 2 fixes.

**Spot-check method:** One day per week (`D01`), compare Day-totals kcal/P rows to `recipe-index.md` v1.1.

| Week | Day file IDs (BRK/LUN/DIN) | Claimed Sum kcal/P | Index row check | Matches PHASE5 table / VARIETY_LOG / WEEK_QA? |
|-----:|----------------------------|--------------------:|-----------------|-----------------------------------------------|
| 01 | BRK-001 / LUN-001 / DIN-017 | 1970 / 184 | Exact match | **Yes** |
| 02 | BRK-011 / LUN-009 / DIN-002 | 1950 / 184 | Exact match | **Yes** |
| 03 | BRK-002 / LUN-008 / DIN-034 | 2020 / 180 | Exact match | **Yes** |
| 04 | BRK-008 / LUN-027 / DIN-013 | 1960 / 184 | Exact match | **Yes** |
| 05 | BRK-006 / LUN-016 / DIN-013 | 2022 / 184 | Exact match | **No** — validation lists BRK-007 / LUN-012 / DIN-021 · 1950 / 184 |
| 06 | BRK-014 / LUN-034 / DIN-019 | 2012 / 178 | Exact match | **No** — validation lists BRK-003 / LUN-025 / DIN-010 · 2000 / 180 |
| 07 | BRK-023 / LUN-010 / DIN-026 | 1964 / 184 | Exact match | **No** — validation lists BRK-002 / LUN-038 / DIN-028 · 1950 / 178 |
| 08 | BRK-008 / LUN-016 / DIN-033 | 1968 / 177 | Exact match | **No** — validation lists BRK-008 / LUN-003 / DIN-017 · 1978 / 185 |

**Conclusion**

- **W01–W04:** Live days align with PHASE5 / VARIETY_LOG / WEEK_QA; spot kcal/P vs index **PASS**.
- **W05–W08:** Day files have been rewritten; kcal/P still land in window and match index on the *current* IDs, but **PHASE5_VALIDATION.md can no longer be treated as a PASS for the published tree**.
- WEEK_QA.md for weeks 05–08 still documents the **old** ID tables → same Critical desync.

### Finding — Critical
**C1.** PHASE5_VALIDATION **PASS is stale.** Validation, VARIETY_LOG, and WEEK_QA (W05–08) do not describe current `days/*.md`. Do not ship claiming Phase 5 validation-clean until re-validation against the live day set.

---

## 2. Variety — VARIETY_LOG.md

**Rules (MEAL_ENGINE):** BRK not within prior 6 days · LUN/DIN not within prior 9 days · no DST/ICE on consecutive days.

**On the log artifact alone**

- BRK 7-day / LUN·DIN 10-day windows: **no violations** found (consistent with PHASE5_VALIDATION variety PASS).
- Dessert/ICE placements in the log: gaps ≥1 intervening day (**PASS**).

**Live day files (W05–08 rewrite)** — DST/ICE pattern is every other day (e.g. W05 D02 DST · D04 ICE · D06 DST; W08 D02 DST · D04 ICE · D06 DST): **non-consecutive → dessert rule OK** on this pattern. Rolling BRK/LUN/DIN windows against the *new* IDs were **not** re-certified system-wide in this QA (blocked by C1); treat as **requiring full re-run**.

### Finding — Major
**M1.** VARIETY_LOG.md (and WEEK_QA variety claims) are **out of date** vs live W05–08 day cards. Log-only PASS does not certify publication days.

---

## 3. Practicality — office-friendly lunches

| Week | Weekday D1–D5 office-friendly (day cards / WEEK_QA) | Present in week? |
|-----:|------------------------------------------------------:|:----------------:|
| 01 | 5/5 | Yes |
| 02 | 3/5 | Yes |
| 03 | 3/5 | Yes |
| 04 | 3/5 | Yes |
| 05 | 5/5 | Yes |
| 06 | 5/5 | Yes |
| 07 | 5/5 | Yes |
| 08 | 5/5 | Yes |

MEAL_ENGINE requires inclusion of office-suitable lunches; WEEK_QA for W02–04 already records 3/5 as Overall PASS.

### Finding — Minor
**m1.** Office-friendly lunches exist in **all 8 weeks**, but W02–W04 cover only **3/5 weekdays**. Acceptable if product copy does not promise “every workday”; tighten if marketing/contract implies 5/5.

---

## 4. Fat / Fiber — mid-window placeholders

| Cohort | Pattern | Days |
|--------|---------|-----:|
| W01–W04 | Header shows **62 / 30** + note: carbs/fat/fiber “تُضبط من بطاقات الوصفات” — **not row-summed** | 28 |
| W05–W08 | Header shows **٦٢ / ٣٠** with explicit **«منتصف نافذة · غير مجموع من البطاقات»** | 28 |
| **Total** | Not card-summed Fat/Fiber | **56/56** |

Engine targets: Fat **55–70 g** · Fiber **25–35 g** (aligned with placeholders). DAY QA checkboxes often still tick “card-sum / window” while values are openly non-card-summed.

### Finding — Major
**M2.** Fat/Fiber are **commercial QA Major**: every day uses mid-window values, not audited recipe-card sums.  
- W05–08: disclosed → honesty better, still unpublishable as “tracked macros” for Fat/Fiber.  
- W01–04: numeric **62/30** without “غير مجموع” reads as measured → **misleading precision** (same Major, slightly worse presentation).

Not Critical for kcal/P (those are index-summed), but **do not claim full macro auditability** in marketing/QA.

---

## 5. Scientific consistency (~2000 kcal / ~180 g P)

| Source | Calories | Protein | Fat | Fiber |
|--------|----------|---------|-----|-------|
| `MEAL_ENGINE.md` | 1950–2050 | 175–185 g | 55–70 g | 25–35 g |
| Ch.08 `08-calories-macros` | 1950–2050; midpoint **~2000 · ~180 g P** | 175–185 g | 55–70 g | 25–35 g |
| Phase 5 day windows | 1950–2050 | 175–185 g | (placeholder mid) | (placeholder mid) |

**PASS** — program targets match the engine and chapter 08 scientific frame. Spot-check day sums sit near the ~2000 / ~180 midpoint inside the published windows.

---

## 6. Shopping lists — all 8 weeks?

| Week | `shopping-list.md` exists? | Aligned to **current** day IDs? |
|-----:|:--------------------------:|--------------------------------|
| 01 | **Yes** | Yes (matches validated week) |
| 02 | **Yes** | Yes |
| 03 | **Yes** | Yes |
| 04 | **Yes** | Yes |
| 05 | **Yes** | **No** — list still cites e.g. BRK-007 / LUN-012 / DIN-021; days use BRK-006 / LUN-016 / DIN-013 … |
| 06 | **Yes** | **No** — list = old BRK-003 / LUN-025 / DIN-010 set; days use BRK-014 / LUN-034 / DIN-019 … |
| 07 | **Yes** | **No** — list = old BRK-002 / LUN-038 …; days use BRK-023 / LUN-010 … |
| 08 | **Yes** | **No** — list = old BRK-008 / LUN-003 / DIN-017 …; days use BRK-008 / LUN-016 / DIN-033 … |

### Finding — Critical
**C2.** Files exist for all 8 weeks, but **W05–W08 shopping lists do not match live meal-day recipe IDs**. Shipping would send readers to buy the wrong week basket.

---

## Severity roll-up

### Critical
| ID | Issue |
|----|--------|
| C1 | PHASE5_VALIDATION / WEEK_QA / VARIETY_LOG **PASS state ≠ live W05–08 day cards** |
| C2 | Shopping lists W05–08 **exist but wrong IDs** vs current days |

### Major
| ID | Issue |
|----|--------|
| M1 | Variety log / WEEK_QA variety claims not updated after rewrite |
| M2 | Fat/Fiber **56/56** mid-window placeholders (not card-summed); W01–04 look falsely precise |

### Minor
| ID | Issue |
|----|--------|
| m1 | Office-friendly weekday coverage 3/5 on W02–W04 |

---

## Publication gate

**Blocked** until:

1. Re-sync VARIETY_LOG + all WEEK_QA + PHASE5_VALIDATION to live `days/*.md` (or restore days to the validated set).  
2. Rebuild shopping lists W05–08 from the authoritative day IDs.  
3. Decide/productize Fat/Fiber: either card-sum all 56 days or standardize disclosed “window midpoint” language (and uncheck false “card-sum” QA ticks).

Scientific target framing (ch.08 ↔ MEAL_ENGINE ↔ day kcal/P windows) is **not** the blocker.

---

*End QA7.*
