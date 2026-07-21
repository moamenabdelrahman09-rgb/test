# Final Publication QA — Chapters & Front/Back Matter (`_qa7_chapters`)

**Handbook:** دليل خسارة الدهون الذكي · Project Atlas  
**Scope:** Read-only audit of `00-front-matter`, `part-01`–`part-03` chapters; Parts VI–VII folders; back matter; TOC links; `EXPORT_ORDER.md` vs `MANIFEST.md`  
**Date:** 2026-07-15  
**Verdict for commercial release:** **NOT READY** — Parts VI–VII and back-matter glossary/references are scaffolds only; hero art still placeholder across authored chapters.

---

## Summary counts

| Severity | Count (distinct findings) |
|----------|---------------------------|
| Critical | 15+ (12 unfinished chapter folders + 2 back-matter scaffolds + oversell/TOC gap clustering) |
| Major    | ~30 chapter hero placeholders + TOC deep-link gaps + EXPORT/MANIFEST appendix conflict + 3 Latin mixups |
| Minor    | Cover EN lines, loanword `skyr`, stale READMEs, a few editorial nits |

---

## 1. Chapter structure audit (`chapter.md`)

**Corpus:** 27 files — `00-front-matter` (5) · `part-01-foundations` (6) · `part-02-food-guide` (10) · `part-03-shopping-prep` (6).

### 1.1 `## أهم النقاط`

| Status | Files |
|--------|--------|
| Present | All content chapters `04-welcome` → `27-cooking-methods` |
| N/A (front specials) | `00-front-matter/01-cover/chapter.md`, `02-copyright/chapter.md`, `03-toc/chapter.md` |

**Findings:** none Critical/Major for missing summary on content chapters.

### 1.2 ماذا ستتعلم

| Status | Files |
|--------|--------|
| Exempt (per brief) | `01-cover`, `02-copyright`, `03-toc` |
| Present | `04-welcome`, `05-how-to-use`, and all part-01 / part-02 / part-03 chapters |

**Findings:** none.

### 1.3 Hero / `[PLACEHOLDER]`

| Status | Files |
|--------|--------|
| Slot present + still `[PLACEHOLDER]` | Every authored content chapter below |
| No hero slot expected | Cover / copyright / TOC |

**Major — hero art incomplete (commercial photo pack not applied):**

- `book/00-front-matter/04-welcome/chapter.md`
- `book/00-front-matter/05-how-to-use/chapter.md`
- `book/part-01-foundations/06-profile-goals/chapter.md`
- `book/part-01-foundations/07-scientific-basics/chapter.md`
- `book/part-01-foundations/08-calories-macros/chapter.md`
- `book/part-01-foundations/09-nutrition-labels/chapter.md`
- `book/part-01-foundations/10-portion-control/chapter.md`
- `book/part-01-foundations/11-raw-vs-cooked/chapter.md`
- `book/part-02-food-guide/12-protein/chapter.md`
- `book/part-02-food-guide/13-carbohydrates/chapter.md`
- `book/part-02-food-guide/14-healthy-fats/chapter.md`
- `book/part-02-food-guide/15-dairy/chapter.md`
- `book/part-02-food-guide/16-fruits/chapter.md`
- `book/part-02-food-guide/17-vegetables/chapter.md`
- `book/part-02-food-guide/18-nuts-seeds/chapter.md`
- `book/part-02-food-guide/19-condiments/chapter.md`
- `book/part-02-food-guide/20-drinks/chapter.md`
- `book/part-02-food-guide/21-smart-swaps/chapter.md`
- `book/part-03-shopping-prep/22-grocery/chapter.md`
- `book/part-03-shopping-prep/23-saudi-supermarkets/chapter.md`
- `book/part-03-shopping-prep/24-kitchen-essentials/chapter.md`
- `book/part-03-shopping-prep/25-meal-prep/chapter.md`
- `book/part-03-shopping-prep/26-food-storage/chapter.md`
- `book/part-03-shopping-prep/27-cooking-methods/chapter.md`

**Missing Hero/[PLACEHOLDER] slot:** none among chapters that should have one (04–27 all carry a صورة / PLACEHOLDER line).

### 1.4 Broken markdown links

| Severity | Finding | Path |
|----------|---------|------|
| — | All TOC and next-chapter links to `chapter.md` targets under front matter / parts 01–03 resolve (files exist). | — |
| Minor | Next-step link is a **directory** (`part-04-recipes/breakfast/`), not a single chapter file; folder exists and has recipe `.md` files, so not a hard 404. | `book/part-03-shopping-prep/27-cooking-methods/chapter.md` |

No Critical broken file links in audited `chapter.md` set.

### 1.5 Latin / Cyrillic corruption in Arabic headings & body

**Cyrillic in headings:** none found in audited chapters.

**Major — Latin fragments glued into Arabic (looks like incomplete AR localization / corruption):**

| File | Issue |
|------|--------|
| `book/part-02-food-guide/21-smart-swaps/chapter.md` | `وكarb` in learning bullet (should be كارب / الكربوهيدرات) |
| `book/part-02-food-guide/12-protein/chapter.md` | `السnak` under زبادي يوناني (should be السناك) |
| `book/part-02-food-guide/18-nuts-seeds/chapter.md` | `كgarnish` in dek lead (Arabic/Latin mash) |

**Minor — intentional / acceptable bilingual:**

| File | Note |
|------|------|
| `book/00-front-matter/01-cover/chapter.md` | EN subtitle `Practical Evidence-Based Handbook` + `Personalized for Moamen` |
| `book/00-front-matter/02-copyright/chapter.md` | `Project Atlas` brand string |
| `book/part-02-food-guide/21-smart-swaps/chapter.md` | product loanword `skyr` in table |

### 1.6 Blatant grammar / editorial nits

| Severity | Finding | Path |
|----------|---------|------|
| Minor | Subject/verb awkward: «إدخال لحم مثلج … تؤثر القوام» | `book/part-03-shopping-prep/27-cooking-methods/chapter.md` |
| Minor | Next-step hedge «أو راجع المحتوى إن كان قيد الكتابة التالية» reads unfinished for commercial copy | same |
| Major | Welcome promises «الأكل خارج المنزل» as in-book delivery while Part VI is scaffold-only | `book/00-front-matter/04-welcome/chapter.md` |

---

## 2. Part VI & VII — unfinished folders (CRITICAL)

Every listed folder has **README only** (`# pending · …`). **No `chapter.md`.**

### Part VI — `book/part-06-eating-outside/`

| Folder | `chapter.md` | README only |
|--------|--------------|-------------|
| `restaurant/` | **NO** | YES · `pending · p6-restaurant` |
| `fast-food/` | **NO** | YES · `pending · p6-fast-food` |
| `coffee-shops/` | **NO** | YES · `pending · p6-coffee` |
| `cheat-meal/` | **NO** | YES · `pending · p6-cheat` |
| `travel/` | **NO** | YES · `pending · p6-travel` |

**Critical (×5):** unfinished Part VI chapters — blocking commercial release if MANIFEST Parts VI is in scope.

### Part VII — `book/part-07-success/`

| Folder | `chapter.md` | README only |
|--------|--------------|-------------|
| `practical-tips/` | **NO** | YES · `pending · p7-tips` |
| `plateau/` | **NO** | YES · `pending · p7-plateau` |
| `supplements/` | **NO** | YES · `pending · p7-supplements` |
| `hydration/` | **NO** | YES · `pending · p7-hydration` |
| `sleep/` | **NO** | YES · `pending · p7-sleep` |
| `progress-tracker/` | **NO** | YES · `pending · p7-tracker` |
| `faq/` | **NO** | YES · `pending · p7-faq` |

**Critical (×7):** unfinished Part VII chapters — blocking commercial release.

**Note:** Part dividers exist under `book/publication/part-dividers/part-06-eating-outside.md` and `part-07-success.md`, but body chapters are not authored. `EXPORT_ORDER.md` items 17–19 already say “when authored.”

---

## 3. Back matter — glossary & references

| ID | Path | Status |
|----|------|--------|
| `bm-glossary` | `book/99-back-matter/glossary/README.md` | **Scaffold only** — `# pending · bm-glossary` |
| `bm-references` | `book/99-back-matter/references/README.md` | **Scaffold only** — `# pending · bm-references` |
| `bm-index` | `book/99-back-matter/index/README.md` | **Scaffold only** — `# pending · bm-index` |

**Critical:** glossary + references have no chapter content for commercial back matter.  
**Related:** a real recipe index lives at `book/recipe-index.md` (rich; 365 recipes) — not under `99-back-matter/index/`.

---

## 4. TOC link verification

**File:** `book/00-front-matter/03-toc/chapter.md`

### Linked paths — all exist

| Link target | Result |
|-------------|--------|
| `../01-cover/chapter.md` | OK |
| `../02-copyright/chapter.md` | OK |
| `../04-welcome/chapter.md` | OK |
| `../05-how-to-use/chapter.md` | OK |
| `../../part-01-foundations/06-profile-goals/chapter.md` … `11-raw-vs-cooked/chapter.md` | OK (6) |
| `../../part-02-food-guide/12-protein/chapter.md` … `21-smart-swaps/chapter.md` | OK (10) |
| `../../part-03-shopping-prep/22-grocery/chapter.md` … `27-cooking-methods/chapter.md` | OK (6) |

### Unlinked sections (plain text only)

| Severity | Section | Issue |
|----------|---------|--------|
| Major | الجزء الرابع — الوصفات | Category names listed; **no file links** to `part-04-recipes/*` |
| Major | الجزء الخامس — برنامج 8 أسابيع | Summary only; **no links** to week folders |
| Critical | الجزء السادس / السابع | Listed as if present; targets are README scaffolds (no `chapter.md`) |
| Critical | الملاحق | Glossary / references / index named; folders are pending scaffolds; no links |

---

## 5. `EXPORT_ORDER.md` vs `MANIFEST.md` page-order issues

Sources: `book/publication/EXPORT_ORDER.md` · `book/MANIFEST.md`

| Severity | Issue |
|----------|--------|
| — | Front matter sequence matches: cover → copyright → toc → welcome → how-to-use |
| — | Parts I–III divider + chapter ranges (06→11, 12→21, 22→27) align |
| Major | **Appendices naming conflict:** EXPORT appends `glossary · references · recipe-index.md`; MANIFEST lists `99-back-matter/glossary/`, `references/`, **`index/`**. Different third appendix (`recipe-index.md` at book root vs empty `index/` folder). |
| Critical | EXPORT steps 17–19 defer Part VI–VII “when authored,” while MANIFEST still enumerates full Part VI (5) + VII (7) IDs as part of the book — commercial TOC/marketing treat them as included. |
| Major | EXPORT places `recipe-index.md` in appendices; MANIFEST `bm-index` points at empty scaffold — export assembler may pull wrong / missing index page. |
| Minor | EXPORT cites `part-04-recipes/00-library-overview.md` (exists) then category `architecture.md` + recipes; MANIFEST lists category folders only — order detail differs but not contradictory. |
| Minor | Stale `README.md` still `# pending` under many **completed** part-02/03 chapter folders (e.g. `12-protein/README.md`) while `chapter.md` is authored — hygiene only. |

---

## 6. Consolidated finding list (by severity)

### Critical

1. Part VI unfinished — `part-06-eating-outside/restaurant/` (README only)  
2. Part VI unfinished — `…/fast-food/`  
3. Part VI unfinished — `…/coffee-shops/`  
4. Part VI unfinished — `…/cheat-meal/`  
5. Part VI unfinished — `…/travel/`  
6. Part VII unfinished — `part-07-success/practical-tips/`  
7. Part VII unfinished — `…/plateau/`  
8. Part VII unfinished — `…/supplements/`  
9. Part VII unfinished — `…/hydration/`  
10. Part VII unfinished — `…/sleep/`  
11. Part VII unfinished — `…/progress-tracker/`  
12. Part VII unfinished — `…/faq/`  
13. Back matter glossary scaffold — `99-back-matter/glossary/README.md`  
14. Back matter references scaffold — `99-back-matter/references/README.md`  
15. TOC + welcome present Parts VI–VII / appendices as book contents while bodies are pending  
16. MANIFEST vs EXPORT: Parts VI–VII listed as product scope but export order explicitly deferred  

### Major

1. All 24 content chapters (04–27) still use `[PLACEHOLDER]` hero art (paths in §1.3)  
2. TOC has no navigable links for Parts IV–V (and no real targets for VI–VII / appendices) — `00-front-matter/03-toc/chapter.md`  
3. EXPORT_ORDER appendix third item ≠ MANIFEST `bm-index` (`recipe-index.md` vs `99-back-matter/index/`)  
4. Latin mash `وكarb` — `part-02-food-guide/21-smart-swaps/chapter.md`  
5. Latin mash `السnak` — `part-02-food-guide/12-protein/chapter.md`  
6. Latin mash `كgarnish` — `part-02-food-guide/18-nuts-seeds/chapter.md`  

### Minor

1. Cover EN branding lines — `00-front-matter/01-cover/chapter.md`  
2. `Project Atlas` on copyright — `00-front-matter/02-copyright/chapter.md`  
3. Loanword `skyr` — `21-smart-swaps/chapter.md`  
4. Directory-style next link to breakfast recipes — `27-cooking-methods/chapter.md`  
5. Grammar/editorial nits in cooking-methods next + freezer sentence  
6. Stale pending READMEs beside finished `chapter.md` in parts 02–03  
7. `99-back-matter/index/` scaffold while `book/recipe-index.md` holds real index data  

---

## Gate recommendation

| Gate | Result |
|------|--------|
| Structure of parts 01–03 + front content chapters | PASS (learn / summary / next present) |
| Link integrity (parts 01–03 + front TOC links) | PASS |
| Commercial completeness (VI, VII, glossary, references) | **FAIL** |
| Visual heroes | **FAIL** (placeholders remain) |
| TOC completeness vs MANIFEST | **FAIL** |

**Do not commercially publish** until Parts VI–VII `chapter.md` bodies, glossary/references content, hero assets (or accepted no-photo policy), TOC deep links, and EXPORT↔MANIFEST appendix alignment are resolved.

---

*Read-only QA. No content files modified. Report only: `book/publication/_qa7_chapters.md`.*
