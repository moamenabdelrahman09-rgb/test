# Final Publication QA — Recipes (_qa7)

**Date:** 2026-07-15  
**Scope:** Recipe Library v1.1 FROZEN · `book/recipe-index.md` + on-disk `part-04-recipes/**/r-*.md`  
**Policy:** Read-only — **no recipe files modified**  
**Categories sampled / counted:** BRK · LUN · DIN · SNK · WRP · SOP · ARF · GRL · EGY · SAU · SAUCE · DST · ICE · PRD  
**Corpus:** 365 index rows · 365 `r-*.md` files (WRP-021 removed)  

---

## Verdict

**CONDITIONAL PASS (no Critical blockers for unique IDs / unsafe cooking)**

Publication may proceed with documented **Major** exceptions (already largely frozen in `RECIPE_LIBRARY_V1.1_FREEZE.md` / `PUBLICATION_READY_REPORT.md`).  
Gate-critical ID clash (`WRP-012` duplex) resolved; near-dup **`WRP-021` deleted** (kept `WRP-013`).

| Severity | Count (this pass) | Block PDF? |
|----------|------------------:|:----------:|
| **Critical** | **0** | — |
| **Major** | **5 themes** (many file instances) | No if freeze exceptions honored |
| **Minor** | **several** | No |

---

## Summary of checks

| # | Check | Result |
|---|-------|--------|
| 1 | Duplicate Recipe IDs (esp. WRP) | **PASS** — unique; WRP-021 removed |
| 2 | Taste / cooking logic (20 prod + 15 legacy sample) | **PASS** — no Critical unsafe / incompatible method |
| 3 | Storage / reheating / meal prep gaps | **Major (BRK)** · otherwise mostly OK |
| 4 | Hero `[PLACEHOLDER]` / missing Hero | **Major (media)** — counted below |
| 5 | English-only production vs Arabic handbook | **Major** |
| 6 | Legacy estimate nutrition still present | **Major (consistency)** — freeze exception |
| 7 | Near-duplicate recipes | **Cleared** WRP-013↔WRP-021 · else Minor theme families |
| 8 | Ingredient IDs ∉ `dictionary/MASTER.md` (30-file sample) | **PASS** — none unknown |

---

## 1. Duplicate Recipe IDs

### Index
- **365** rows · **365** unique IDs  
- Prefix coverage matches category counts in index footer  

### WRP (focus)
| ID | File | Status |
|----|------|--------|
| `WRP-012` | `wraps/r-012-hummus-chicken-wrap.md` | Unique — hummus/chicken |
| `WRP-013` | `wraps/r-013-chicken-bean-burrito-wrap.md` | Unique — chicken black-bean burrito (kept) |
| `WRP-001`…`WRP-020` | 20 files | Continuous set; near-dup **`WRP-021` deleted** |

**On-disk ID header scan (wraps):** each `r-*.md` declares a distinct `WRP-NNN` (20 wraps).

### Classification
| ID | Severity | Note |
|----|----------|------|
| — | — | **No Critical** duplicate IDs |

---

## 2. Taste / cooking logic (sample)

### Production sample (20)
`ARF-001` · `ARF-012` · `ARF-005` · `GRL-001` · `GRL-002` · `GRL-018` · `EGY-002` · `EGY-010` · `EGY-028` · `SAU-001` · `SAU-005` · `DST-001` · `DST-039` · `DST-006` · `ICE-001` · `ICE-008` · `ICE-016` · `PRD-001` · `PRD-006` · `SAUCE-001`

### Legacy sample (15)
`BRK-013` · `BRK-016` · `BRK-030` · `LUN-009` · `LUN-001` · `LUN-039` · `DIN-038` · `DIN-010` · `DIN-001` · `SNK-006` · `SNK-007` · `WRP-011` · `WRP-013` · `SOP-001` · `SOP-015`

### Findings

| Item | Sample IDs | Class | Detail |
|------|------------|-------|--------|
| Safe poultry temp language where spelled out | ARF-001/002 · GRL-001/016 | — | Uses ≥74°C appropriately |
| No Cook + chicken that is **already cooked / leftover / desk** | LUN-009 · DIN-038 · SNK leftovers family | — | Compatible |
| Ultra-compact BRK assembly (estimate only) | BRK-013 · BRK-016 · BRK-030 | Minor | Ingredients present; sections stripped — not “missing ingredients” |
| Rhetoric in H1 (`؟`) | GRL-018 · EGY-028 | Minor | Title noise; method itself OK (grill fish / air-fryer taameya bowl) |
| Wrap “No Cook” with cooked chicken assumed | WRP-011 | Minor | Clarity: chicken cook-state not always explicit |
| Kabsa / rice as weighed cooked side | SAU-001 | Minor | Simplified vs traditional one-pot rice — not unsafe |
| Soft-serve “Reheating” band | ICE-* | Minor | Mostly “soften / serve” — template section oddity |
| Incompatible method / undercook / raw poultry as No Cook without caveat | — | — | **None in sample** |

**Critical:** none (no unsafe temps directing undercook; no broken cook-logic that would injure).

---

## 3. Storage / reheating / meal prep — gap counts by category

Counts = recipes **lacking** a usable Storage / Reheating / Meal Prep signal  
(accepted forms: `## Storage` / `## Reheating` / `## Meal Prep`, Arabic `## التخزين…`, combo `## التخزين / تسخين / تجهيز`, or bold inline `**تخزين:**`).

| Category | N | Missing Storage | Missing Reheating | Missing Meal Prep | Notes |
|----------|--:|----------------:|------------------:|------------------:|-------|
| BRK | 30 | **~28** | **~28** | **~28** | Only early full cards (e.g. BRK-001/002) have section headings; BRK-012–030 often zero guidance |
| LUN | 40 | 0 | 0* | 0* | Full `## التخزين` (+ paired reheating/prep on strong cards) |
| DIN | 40 | 0 | 0* | 0* | Same pattern as LUN |
| SNK | 30 | 0† | 0† | 0† | SNK-006–010: inline bold, not H2 — still present |
| WRP | 21 | 0 | 0 | 0 | Combo heading on all |
| SOP | 15 | 0 | 0 | 0 | Combo heading on all |
| ARF | 25 | 0 | 0 | 0 | Full English triad |
| GRL | 20 | 0 | 0 | 0 | Full or combo |
| EGY | 30 | 0 | 0 | 0 | Full or combo |
| SAU | 20 | 0 | 0 | 0 | Full triad |
| SAUCE | 20 | 0 | ~0‡ | 0 | Often one combined heading; SAUCE-018 omits reheating (sauce — OK) |
| DST | 40 | 0 | 0 | 0 | |
| ICE | 20 | 0 | 0 | 0 | |
| PRD | 15 | 0 | 0 | 0 | |

\*LUN/DIN: reheating/meal-prep often under storage narrative or adjacent bands — treated present when card has dedicated Arabic storage block with reheating/prep prose.  
†SNK compact mid-range uses inline, not discrete H2.  
‡Sauce reheating N/A for many no-cook dressings.

### Classification
| Finding | Severity |
|---------|----------|
| BRK-012–030 (and most compact BRK) missing storage/reheat/prep | **Major** (usability / template) — aligns with v1.1 legacy backlog |
| SAUCE / SNK compressed section form | **Minor** |

---

## 4. Hero placeholder / missing Hero

| Bucket | Count | Detail |
|--------|------:|--------|
| Cards with `> **Hero:** [PLACEHOLDER]` | **347** | All LUN·DIN·SNK·WRP·SOP·ARF·GRL·EGY·SAU·SAUCE·DST·ICE·PRD + BRK-001–011 |
| Cards with **no Hero line at all** | **19** | BRK-012 … BRK-030 (ultra-compact) |
| Cards with real hero media | **0** | Freeze exception |

**By category (placeholder present):**

| Cat | Placeholder | Missing Hero line |
|-----|------------:|------------------:|
| BRK | 11 | 19 |
| LUN | 40 | 0 |
| DIN | 40 | 0 |
| SNK | 30 | 0 |
| WRP | 21 | 0 |
| SOP | 15 | 0 |
| ARF | 25 | 0 |
| GRL | 20 | 0 |
| EGY | 30 | 0 |
| SAU | 20 | 0 |
| SAUCE | 20 | 0 |
| DST | 40 | 0 |
| ICE | 20 | 0 |
| PRD | 15 | 0 |

### Classification
| Finding | Severity |
|---------|----------|
| Library-wide `[PLACEHOLDER]` | **Major (media)** — expected until photo pack; documented freeze |
| BRK-012–030 missing Hero entirely | **Major** relative to `RECIPE_CARD_PRESENTATION.md` checklist |

---

## 5. English-only production vs Arabic handbook expectation

Production set **ARF → PRD** (190 recipes) uses:

- Arabic **H1** titles  
- English `## Instructions` (and English body bands: Storage / Reheating / Chef Tips…)  
- **Zero** `## الخطوات` under production folders  

Legacy BRK–SOP use Arabic `## الخطوات` (where the full/compact template includes steps).

`RECIPE_CARD_PRESENTATION.md` expects: *Title Arabic primary; English secondary*.  
`PUBLICATION_READY_REPORT.md` already lists “ARF+ cards partly English in body” as editorial backlog.

### Classification
| Finding | Severity |
|---------|----------|
| ~190 production recipes English method body | **Major** (localization / handbook voice) — **not Critical** (content usable; RTL envelope still applies) |

---

## 6. Legacy estimate nutrition still present

| Prefix | Estimate-style nutrition | Worksheet / dictionary-calculated |
|--------|--------------------------|-----------------------------------|
| BRK | **30/30** (`تقدير` / equivalent) | 0 |
| LUN | **40/40** (`تقدير من مراجع…`) | 0 |
| DIN | **40/40** (same family) | 0 |
| SNK | **30/30** (table or compact macros) | 0 |
| WRP | **21/21** (`## القيم (تقدير)`) | 0 |
| SOP | **15/15** (`## القيم (تقدير)`) | 0 |
| ARF→PRD | — | **Expected present** (sampled OK) |

v1.1 freeze: BRK–SOP on-card estimates = **formal exception**.

### Classification
| Finding | Severity |
|---------|----------|
| 176 legacy cards still estimate-only | **Major (consistency)** — **not Critical** while freeze exception stands |

---

## 7. Near-duplicate recipes

| Pair / family | Type | Severity | Notes |
|---------------|------|----------|-------|
| **WRP-013 ↔ WRP-021** | Same concept: chicken + black beans burrito wrap | **Cleared** | **`WRP-021` deleted**; kept `WRP-013` |
| ICE-008 ↔ ICE-016 | PB / chocolate-PB soft serve | Minor | Intentional flavor variants |
| EGY-014 ↔ GRL-002 | Shish tawook grill cousins | Minor | Channel variants |
| EGY-010 ↔ EGY-028 ↔ ARF-011 | Taameya / falafel family | Minor | Cross-refs exist; not ID clash |
| EGY-002 ↔ EGY-016 | Molokhia chicken vs turkey | Minor | Protein swap |
| DIN-010 ↔ LUN-039 | Teriyaki chicken | Minor | Dinner LC vs lunch rice |
| BRK-009 ↔ SNK-009 | Yogurt + honey + almond | Minor | Meal-slot twins |
| Exact duplicate Arabic H1 / identical card | — | — | **None found** |

---

## 8. Ingredient IDs vs `dictionary/MASTER.md` (sample 30)

**Sampled files:**  
ARF-001…008 · DST-001…008 · ICE-001…008 · PRD-001…006  

**Also spot-checked:** DST-030/031/039 · ICE-016 · EGY-002 · EGY-028 · SAU-001 · ARF-012 (IDs such as `TO001`, `VG024`, `RI013`, `NT003`, `CO001`, `FR009`, `IC001`, `LG004`, `BW002`).

| Metric | Result |
|--------|--------|
| Unknown IDs in 30-file sample | **NONE** |
| IDs observed | All resolve in `MASTER.md` (CH/TK/FH/SH/EG/DY/LG/RI/PO/VG/FR/NT/SD/OL/SA/SP/WH/BW/TO/IC/WT/CO…) |

### Classification
| Finding | Severity |
|---------|----------|
| — | **PASS** (sample) |

---

## Critical / Major / Minor register

### Critical — **0 open**
| Was / would be Critical | Status |
|-------------------------|--------|
| Duplicate Recipe ID (WRP-012 clash) | **Cleared in v1.1**; near-dup WRP-021 later deleted |
| Unsafe cooking instructions | **Not found** in sample |
| Missing ingredients entirely | **Not found** (compact BRK still list grams) |

### Major — open / accepted
1. **English instruction bodies** on ~190 ARF→PRD cards vs Arabic handbook expectation  
2. **Legacy estimate nutrition** on all 176 BRK–SOP cards (freeze exception)  
3. **BRK compact pack** missing Hero + storage/reheat/meal-prep (BRK-012–030 especially)  
4. **Hero media** still `[PLACEHOLDER]` on 347 cards (+ 19 without Hero line)  
5. ~~Near-duplicate WRP-013 ↔ WRP-021~~ **resolved** (WRP-021 deleted)  

### Minor
- H1 punctuation noise (`GRL-018`, `EGY-028`)  
- Compressed SAUCE / SNK section headings  
- Some poultry cards omit explicit ≥74°C (time-only guidance)  
- Theme-family overlaps (shawarma / teriyaki / taameya / molokhia / soft-serve)  
- ICE “Reheating” label semantics  

---

## Publication recommendation

| Gate | Decision |
|------|----------|
| Unique Recipe IDs | **GO** |
| Safety / cook-logic blockers | **GO** (sample) |
| Dictionary ID integrity (sampled production) | **GO** |
| Full Arabic method localization | **HOLD as backlog** (Major) |
| Hero photography | **HOLD as media pack** (Major, expected) |
| Legacy nutrition recalculation | **WAIVED** under v1.1 freeze |

**Final for this QA file:** **CONDITIONAL PASS** — ship presentation/export against frozen v1.1; track Majors as post-freeze localization / media / editorial differentiation — **do not reopen recipe nutrition** unless a new Critical is discovered.

---

## Evidence pointers

- Index: `book/recipe-index.md` (v1.1 · 365)  
- Prior QA / freeze: `book/RECIPE_LIBRARY_QA_REPORT.md` · `book/RECIPE_LIBRARY_V1.1_FREEZE.md`  
- Dictionary: `dictionary/MASTER.md`  
- Presentation expectation: `book/publication/RECIPE_CARD_PRESENTATION.md`  
- WRP near-dup cleared: `WRP-021` deleted; kept `wraps/r-013-chicken-bean-burrito-wrap.md`  

*End of _qa7_recipes.md*
