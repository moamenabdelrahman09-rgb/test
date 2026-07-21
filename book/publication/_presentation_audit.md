# Phase VI — Presentation Readiness Audit

**Date:** 2026-07-15  
**Scope:** All `chapter.md` under `00-front-matter`, `part-01-foundations`, `part-02-food-guide`, `part-03-shopping-prep` (**27 chapters**), plus samples: 1 meal day, 1 BRK recipe, 1 ARF recipe, `recipe-index.md`, `00-library-overview.md`.  
**Mode:** Read-only (this file only). Chapter content was **not** modified.

**Checklist per chapter**

1. Opening H1  
2. Learn block (`ماذا ستتعلم` or equivalent)  
3. Closing summary (`أهم النقاط`)  
4. Callouts (`نصيحة` / `تنبيه` / `خلاصة`)  
5. RTL issues (LTR-only blocks, mixed punctuation / script chaos)  
6. Oversized tables (>12 data rows)  
7. Missing white-space separators (`---`)  
8. Inconsistent heading levels (repeated mid-chapter H1)

---

## Executive summary counts (27 chapters)

| Check | Pass | Fail / flag | Notes |
|------:|-----:|------------:|-------|
| Opening H1 | **27** | **0** | All chapters start with a single `#` title |
| Learn block | **24** | **3** | Missing: `01-cover`, `02-copyright`, `03-toc` |
| Closing `أهم النقاط` | **24** | **3** | Same three front-matter specials |
| Canonical callouts | **23** | **4** | Missing: cover, copyright, toc; non-canonical only: `25-meal-prep` |
| Mid-chapter repeated H1 | **27** | **0** | Exactly one H1 per file (opening) |
| Oversized tables (>12 rows) | **27** | **0** | Largest content table ≈10 data rows (`06-profile-goals`) |
| Separators `---` | partial | see below | Body separators mostly present; trailing cluster incomplete |
| RTL / script issues | — | **5+ chapters flagged** | Corrupt headings + Latin bleed; see details |

**Separator detail**

| Issue | Count |
|-------|------:|
| No `---` anywhere | **1** (`03-toc`) |
| Has body `---` but **no** `---` before `## أخطاء شائعة` / `## الخطوة التالية` | **24** (all chapters that have that closing triad: `04`–`27`) |
| Front-matter specials with partial/none | cover ✓ one rule; copyright ✓ two rules; toc ✗ |

**Presentation readiness verdict (Phase VI structure):** Content chapters **04–27** are largely presentation-shaped (H1 → learn → body → summary). Hard blockers before print polish: **two corrupt H2 strings** (`09`, `19`), **non-canonical callout + Latin bleed in `25`**, and **closing `---` inconsistency across 24 chapters**. Front-matter cover/copyright/toc are intentionally atypical pages.

---

## Legend

| Mark | Meaning |
|------|---------|
| ✓ | Present / OK |
| ✗ | Missing |
| ⚠ | Present but incomplete / nonstandard / needs polish |
| N/A | Not expected for page type (noted explicitly) |

---

## Per-chapter matrix

### 00-front-matter (5)

| # | Path | H1 | Learn | Summary | Callouts | RTL | Tables >12 | `---` | Mid H1 |
|---|------|:--:|:-----:|:-------:|:--------:|:---:|:----------:|:-----:|:------:|
| 01 | `00-front-matter/01-cover/chapter.md` | ✓ | ✗ | ✗ | ✗ | ⚠ EN subtitle | ✓ none | ✓ (1) | ✓ |
| 02 | `00-front-matter/02-copyright/chapter.md` | ✓ | ✗ | ✗ | ✗ | ✓ mostly AR | ✓ none | ✓ | ✓ |
| 03 | `00-front-matter/03-toc/chapter.md` | ✓ | ✗ | ✗ | ✗ | ✓ | ✓ none | ✗ **none** | ✓ |
| 04 | `00-front-matter/04-welcome/chapter.md` | ✓ | ✓ | ✓ | ✓ tip/alert/summary | ✓ | ✓ none | ⚠ body OK; trailing gap | ✓ |
| 05 | `00-front-matter/05-how-to-use/chapter.md` | ✓ | ✓ | ✓ | ✓ tip + summary (+ خطأ شائع) | ✓ | ✓ (≤5 rows) | ⚠ trailing gap | ✓ |

**Notes — front matter**

- **01-cover:** Opening H1 present. English LTR line `Practical Evidence-Based Handbook` + `Personalized for Moamen`. No learn/summary/callouts (acceptable for cover if treated as special page).
- **02-copyright:** Legal page; learn/summary/callouts absent by nature. Separators between disclaimer blocks OK.
- **03-toc:** Navigation page only; no learn/summary/callouts; **zero `---` rules** between part sections — densest presentation gap in front matter.
- **04 / 05:** Full chapter pattern; callouts strong on welcome (`نصيحة` / `تنبيه` / `خلاصة`). Trailing sections `أخطاء شائعة` / `الخطوة التالية` lack `---` after `أهم النقاط`.

### part-01-foundations (6)

| # | Path | H1 | Learn | Summary | Callouts | RTL | Tables >12 | `---` | Mid H1 |
|---|------|:--:|:-----:|:-------:|:--------:|:---:|:----------:|:-----:|:------:|
| 06 | `.../06-profile-goals/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (10 rows max) | ⚠ trailing gap | ✓ |
| 07 | `.../07-scientific-basics/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 08 | `.../08-calories-macros/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 09 | `.../09-nutrition-labels/chapter.md` | ✓ | ✓ | ✓ | ✓ | ⚠ **corrupt H2** | ✓ | ⚠ trailing gap | ✓ |
| 10 | `.../10-portion-control/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 11 | `.../11-raw-vs-cooked/chapter.md` | ✓ | ✓ | ✓ | ✓ (`خلاصة` + `خطأ شائع / تنبيه`) | ✓ | ✓ | ⚠ trailing gap | ✓ |

**RTL / text integrity — 09**

- H2 reads: `## كلمات تسويقية لا sufficiency` — English fragment leaked into Arabic heading. Likely intended Arabic equivalent of “don’t trust / insufficient as claims” (e.g. لا تكفي / لا تُعتمد). **Print blocker.**

### part-02-food-guide (10)

| # | Path | H1 | Learn | Summary | Callouts | RTL | Tables >12 | `---` | Mid H1 |
|---|------|:--:|:-----:|:-------:|:--------:|:---:|:----------:|:-----:|:------:|
| 12 | `.../12-protein/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 13 | `.../13-carbohydrates/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 14 | `.../14-healthy-fats/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 15 | `.../15-dairy/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ none major | ⚠ trailing gap | ✓ |
| 16 | `.../16-fruits/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 17 | `.../17-vegetables/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ none | ⚠ trailing gap | ✓ |
| 18 | `.../18-nuts-seeds/chapter.md` | ✓ | ✓ | ✓ | ✓ `تنبيه` | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 19 | `.../19-condiments/chapter.md` | ✓ | ✓ | ✓ | ✓ | ⚠ **Cyrillic in H2** | ✓ | ⚠ trailing gap | ✓ |
| 20 | `.../20-drinks/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 21 | `.../21-smart-swaps/chapter.md` | ✓ | ✓ | ✓ | ✓ | ⚠ `skyr` LTR token | ✓ | ⚠ trailing gap | ✓ |

**RTL / text integrity — 19**

- H2: `## يُوزن أو يُ ограничи` — Cyrillic `ограничи` corrupted into Arabic (almost certainly intended `يُقيَّد` or similar). **Print blocker.**

### part-03-shopping-prep (6)

| # | Path | H1 | Learn | Summary | Callouts | RTL | Tables >12 | `---` | Mid H1 |
|---|------|:--:|:-----:|:-------:|:--------:|:---:|:----------:|:-----:|:------:|
| 22 | `.../22-grocery/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ none | ⚠ trailing gap | ✓ |
| 23 | `.../23-saudi-supermarkets/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 24 | `.../24-kitchen-essentials/chapter.md` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ none | ⚠ trailing gap | ✓ |
| 25 | `.../25-meal-prep/chapter.md` | ✓ | ✓ | ✓ | ⚠ **non-canonical** (`تجهيز وجبات` only) | ⚠ `سnakات` Latin mix | ✓ | ⚠ trailing gap | ✓ |
| 26 | `.../26-food-storage/chapter.md` | ✓ | ✓ | ✓ | ✓ `تنبيه` | ✓ | ✓ | ⚠ trailing gap | ✓ |
| 27 | `.../27-cooking-methods/chapter.md` | ✓ | ✓ | ✓ | ✓ `نصيحة الشيف` | ✓ | ✓ | ⚠ trailing gap | ✓ |

**25-meal-prep details**

- Blockquote present but label is `تجهيز وجبات`, not `نصيحة` / `تنبيه` / `خلاصة` → counted fail for canonical callout family.
- Body: `عبّئ سnakات` — Latin `nak` inside Arabic word (should be `سناكات`). Script/encoding chaos.

---

## Shared structural pattern (04–27)

Observed template (presentation-positive):

1. `#` title  
2. One-line deck  
3. Image PLACEHOLDER callout  
4. `---`  
5. `## ماذا ستتعلم`  
6. Body `##` sections with periodic `---`  
7. `## أهم النقاط`  
8. `## أخطاء شائعة` *(no preceding `---`)*  
9. `## الخطوة التالية` *(no preceding `---`)*

**Inconsistent heading levels:** Pass — H1 only at file start; body uses H2/H3 appropriately (e.g. protein/dairy card subsections).

**Oversized tables in chapters:** Pass — no content chapter exceeds 12 data rows. Reference: profile targets table has **10** rows.

**PLACEHOLDER images:** Nearly all content chapters still carry `> **صورة الفصل:** [PLACEHOLDER…]`. Not in the eight checklist items, but notes Phase VI visual readiness unfinished.

---

## Sample files (out of 27, presentation-adjacent)

### 1) Meal day — `part-05-8-week-program/week-01/days/day-01.md`

| Check | Result |
|-------|--------|
| Opening H1 | ✓ `# اليوم 01 · الأسبوع 01 · \`p5-w01-d01\`` |
| Learn block | ✗ N/A for day cards (operational, not didactic chapter) |
| Closing summary | ✗ (has `### DAY QA` checklist instead) |
| Callouts | ⚠ one info blockquote; no نصيحة/تنبيه/خلاصة |
| RTL | ⚠ heavy LTR: `Library`, `Office-friendly`, `Day totals`, English slot labels, backticks IDs |
| Tables >12 | ✓ small macros + 6-row day totals |
| `---` | ✓ one rule before totals |
| Mid H1 | ✓ |

**Presentation note:** Day template is bilingual ops English-first in QA/totals; Arabic meal headers coexist. Fine for engine QA; weaker for reader-facing RTL handbook polish.

### 2) BRK recipe — `part-04-recipes/breakfast/r-001-greek-yogurt-berry-almond.md`

| Check | Result |
|-------|--------|
| Opening H1 | ✓ Arabic-first `BRK-001 — …` |
| Learn | ✗ N/A (recipe card) |
| Summary | ⚠ has tips / common mistakes; not `أهم النقاط` |
| Callouts | ⚠ Hero PLACEHOLDER; chef tips as section not tip callout |
| RTL | ⚠ some EN tokens (`Easy`, `Moderate Cost`, `skyr`, ID codes) but body Arabic-led |
| Tables | ✓ small ingredient/nutrition tables |
| `---` | ✓ between major card sections |
| Mid H1 | ✓ |

**Presentation note:** Closest to handbook reader style among recipe samples.

### 3) ARF recipe — `part-04-recipes/air-fryer/r-001-lemon-paprika-chicken.md`

| Check | Result |
|-------|--------|
| Opening H1 | ✓ ID + Arabic title |
| Learn / summary | ✗ N/A as didactic chapter |
| Callouts | ✗ Hero PLACEHOLDER only; no Arabic tip/alert/summary callouts |
| RTL | ✗ **Almost entirely English body** (`English name`, Metadata, Instructions, Storage, Chef Tips) |
| Tables | ✓ worksheet ≤8 ingredient rows |
| `---` | ✗ essentially no visual `---` rhythm (H2 stack) |
| Mid H1 | ✓ |

**Presentation note:** Large **RTL / language-consistency gap** vs BRK card. Phase VI handbook voice not applied to this ARF sample (dictionary-era English template).

### 4) `book/recipe-index.md`

| Check | Result |
|-------|--------|
| Opening H1 | ✓ |
| Learn / summary | ✗ index doc |
| Callouts | ✗ |
| RTL | ⚠ bilingual headers; many English category/tag cells |
| Tables >12 | ✗ **~366 data rows** — far over 12-row presentation limit |
| `---` | ✓ before index |
| Mid H1 | ✓ |

**Flag:** Master index is an ops/artifact table, not print-friendly as-is. Needs chunking by category or generated PDF appendix strategy.

### 5) `part-04-recipes/00-library-overview.md`

| Check | Result |
|-------|--------|
| Opening H1 | ✓ |
| Learn / summary | ✗ overview/architecture |
| Callouts | ✗ |
| RTL | ⚠ mixed AR prose + EN progress table (`Legacy estimates → recal later`, `PASS`) |
| Tables >12 | ⚠ progress table = 14 category rows (**>12 → flag**) |
| `---` | ✓ good section rhythm |
| Mid H1 | ✓ |

---

## Fail / flag lists (chapters only)

### Missing learn block (3)

1. `00-front-matter/01-cover/chapter.md`  
2. `00-front-matter/02-copyright/chapter.md`  
3. `00-front-matter/03-toc/chapter.md`  

*(Special pages — treat as intentional unless Phase VI requires didactic wrappers.)*

### Missing closing `أهم النقاط` (3)

1. `01-cover`  
2. `02-copyright`  
3. `03-toc`  

### Missing / non-canonical callouts (4)

1. `01-cover` — none  
2. `02-copyright` — none  
3. `03-toc` — none  
4. `25-meal-prep` — blockquote labeled `تجهيز وجبات` only (no نصيحة/تنبيه/خلاصة)

### Oversized tables (0 chapters)

None in the 27 chapters. Sample flags: `recipe-index.md` (huge), `00-library-overview.md` progress table (14 rows).

### Separator gaps

- **Full miss:** `03-toc`  
- **Trailing gap (no `---` before أخطاء/خطوة):** 24 chapters (`04-welcome` through `27-cooking-methods`)

### Mid-chapter H1 chaos (0)

None.

### RTL / script integrity (high priority)

| File | Issue |
|------|--------|
| `09-nutrition-labels` | H2 ends with English `sufficiency` |
| `19-condiments` | H2 contains Cyrillic `ограничи` |
| `25-meal-prep` | `سnakات` mixed Latin; possible typo `العلمة`→`العلبة` |
| `01-cover` | EN subtitle (mild) |
| `21-smart-swaps` | `skyr` LTR inline (mild) |

---

## Recommended Phase VI presentation fixes (priority)

1. **Fix corrupt headings** in `09` and `19` (print blockers).  
2. **Normalize callout on `25`** to `نصيحة` or `خلاصة`; fix `سnakات`.  
3. **Add `---` before** `## أخطاء شائعة` and `## الخطوة التالية` on all 24 didactic chapters for consistent white-space rhythm.  
4. Decide TOC/cover/copyright **exemption** vs force thin learn/summary wrappers.  
5. For reader PDF: **do not dump** full `recipe-index` as one table; split by category.  
6. Align **ARF (and later library) cards** to BRK Arabic-first presentation if handbook PDF includes recipes.

---

## Count rollup (requested)

| Metric | Count |
|--------|------:|
| Chapters audited | **27** |
| Missing opening H1 | **0** |
| Missing learn block | **3** |
| Missing `أهم النقاط` | **3** |
| Missing canonical callouts | **4** (3 none + 1 nonstandard) |
| Mid-chapter repeated H1 | **0** |
| Chapters with table >12 rows | **0** |
| Chapters with no `---` at all | **1** |
| Chapters with incomplete trailing `---` | **24** |
| Chapters with severe RTL/script corruption | **2** hard (`09`, `19`) + **1** medium (`25`) |

**Samples:** meal day bilingual/ops; BRK Arabic-friendly; ARF English-dominant; recipe-index oversized; library overview progress table flagged (>12 rows).
