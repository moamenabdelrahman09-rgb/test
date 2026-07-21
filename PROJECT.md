# Project Atlas — دليل خسارة الدهون الذكي

Status: **MASTER_PROMPT v2 locked** — Publishing Director orchestrator  
Next: **approve Phase 0 + Phase 1** · resolve open contradictions · then Phase 2 Architecture

## Orchestration
| Doc | Role |
|-----|------|
| [`MASTER_PROMPT.md`](./MASTER_PROMPT.md) | **v2** Publishing Director · 12 mandatory files · STOP on unresolved conflict |
| [`MASTER_PROMPT_v2.md`](./MASTER_PROMPT_v2.md) | Same as active v2 (reference copy) |
| [`PHASES.md`](./PHASES.md) | Phase 0–7 tracker + open blockers |
| [`QA_GATE.md`](./QA_GATE.md) | FINAL approval gate |
| [`QA_OPS.md`](./QA_OPS.md) | How to run the gate · stamps |
| [`EDITOR.md`](./EDITOR.md) | Editor-in-Chief standards |
| [`EDITORIAL_OPS.md`](./EDITORIAL_OPS.md) | Stage 3 editorial ops |
| [`AUDIT.md`](./AUDIT.md) | Phase 1 deliverable — awaiting approval |

## Mandatory specs (read order / conflict order — MASTER_PROMPT v2)
| # | Doc | Role |
|---|-----|------|
| 1 | [`PRD.md`](./PRD.md) | Product requirements |
| 2 | [`DESIGN_SYSTEM.md`](./DESIGN_SYSTEM.md) | Visual identity |
| 3 | [`BOOK_ARCHITECTURE.md`](./BOOK_ARCHITECTURE.md) | Book flow |
| 4 | [`RECIPE_STANDARD.md`](./RECIPE_STANDARD.md) | Recipe structure |
| 5 | [`MEAL_ENGINE.md`](./MEAL_ENGINE.md) | Meal assembly |
| 6 | [`WRITING_GUIDE.md`](./WRITING_GUIDE.md) | Writing voice |
| 7 | [`QUALITY_RULES.md`](./QUALITY_RULES.md) | Quality rules |
| 8 | [`VISUAL_COMPONENTS.md`](./VISUAL_COMPONENTS.md) | Wireframes |
| 9 | [`INGREDIENTS.md`](./INGREDIENTS.md) | Ingredient dictionary |
| 10 | [`INGREDIENT_TAGS.md`](./INGREDIENT_TAGS.md) | Tag system |
| 11 | [`EDITOR.md`](./EDITOR.md) | Editorial authority |
| 12 | [`QA_GATE.md`](./QA_GATE.md) | Final QA gate |

**Conflict still unresolved after this order → STOP · report · wait · never guess.**

## Supporting docs
| Doc | Role |
|-----|------|
| [`INGREDIENTS.md`](./INGREDIENTS.md) | Canonical ingredient dictionary (single source of truth) |
| [`INGREDIENT_TAGS.md`](./INGREDIENT_TAGS.md) | Official tag system (ingredients · recipes · meal engine) |
| [`dictionary/REGISTRY.md`](./dictionary/REGISTRY.md) | Approved ingredient IDs (recipes may only use these) |
| [`dictionary/TAGS.md`](./dictionary/TAGS.md) | Tag quick index · required sets · contradictions |
| [`WRITING_OPS.md`](./WRITING_OPS.md) | Arabic voice ops · callouts · QA |
| [`VISUAL_COMPONENTS.md`](./VISUAL_COMPONENTS.md) | Wireframes for every reusable page |
| [`styles/components/COMPONENTS.md`](./styles/components/COMPONENTS.md) | Template map |
| [`book/MANIFEST.md`](./book/MANIFEST.md) | Stable IDs · folders · Arabic titles |
| [`book/part-04-recipes/RECIPE_REGISTRY.md`](./book/part-04-recipes/RECIPE_REGISTRY.md) | Category counts (0 / 350) |
| [`book/part-05-8-week-program/MEAL_ENGINE_OPS.md`](./book/part-05-8-week-program/MEAL_ENGINE_OPS.md) | Ops · variety · weekly package |

## Product
| Item | Value |
|------|--------|
| Internal name | Project Atlas |
| Book title | دليل خسارة الدهون الذكي |
| Length target | 250–350 pages |
| Language | Arabic (RTL) |
| Output | Interactive PDF |

## Reader & personalization (PRD)
- Male · 180 cm · ~102 kg · −15+ kg · office · wake 7:30 · big-toe injury
- Daily: **2000 kcal** · **180 g protein** · **3+ L water**
- Meal days: **1950–2050 kcal** · **175–185 g protein**

## Design system
A4 · IBM Plex Sans Arabic · green / dark gray / orange · `styles/book.css` · `styles/preview.html`

## Book flow (architecture)
```
Front Matter → Part I Foundations → Part II Food Guide
→ Part III Shopping & Meal Prep → Part IV Recipes
→ Part V 8-Week Program (56 days) → Part VI Eating Outside
→ Part VII Success → Back Matter
```

Folders live under `book/` — see `book/MANIFEST.md` for every chapter ID.

## Layout contracts
| Type | Order |
|------|--------|
| Chapter | Cover hero → Intro → Main → Tips → Summary → Next |
| Recipe | **15 blocks** — Hero · Name · Description · Quick facts · Ingredients (g) · Equipment · Steps · Nutrition · Chef tips · Storage · Reheating · Meal prep · Substitutions · Common mistakes · Related |
| Daily plan (Meal Engine) | Breakfast · AM snack (opt) · Lunch · PM snack · Dinner · Eve snack (opt) · Water · Totals (1950–2050 / 175–185P / 55–70F / 25–35 fiber) — **approved recipe IDs only** |

## Recipe minimums (RECIPE_STANDARD)
**350** total — Breakfast 30 · Lunch 40 · Dinner 40 · Snacks 30 · Wraps 20 · Air fryer 25 · Grill 20 · Soups 15 · Egyptian 30 · Saudi 20 · Sauces 20 · Desserts 40 · Ice cream 20  
Nutrition: calculated via [`NUTRITION_METHOD.md`](./book/part-04-recipes/NUTRITION_METHOD.md) from [`INGREDIENTS.md`](./INGREDIENTS.md) IDs only — never invented.

## Meal engine (locked)
- No random / invented meals — library recipes only
- Select via official tags (`Office Friendly`, `Emergency Meal`, protein/carb source tags, etc.)
- Variety: breakfast 7d · lunch/dinner 10d · no consecutive desserts
- Protein spread ~30–50 g per main meal
- Weekly: 7 days + shopping + meal prep + **progress check** + notes
- Support: emergency (`Quick` / `Emergency Meal`) · 1 cheat meal/week · restaurant swap
- Trackers: `VARIETY_LOG.md` · `DAY_QA.md`

## Tags (locked)
Only tags in [`INGREDIENT_TAGS.md`](./INGREDIENT_TAGS.md).  
Recipes require: meal-use · difficulty (`Easy`/`Medium`/`Advanced`) · cost · availability · cooking-method · recipe-role.  
Difficulty scale is now defined (was previously undefined in Phase 0 review).

## Writing voice (locked)
MSA Arabic · coach/cookbook author · short & scannable · never robotic/AI/ad/textbook.  
Chapter: title → one-liner → ماذا ستتعلم → content → خلاصة عملية → أهم النقاط · أخطاء · التالي.  
Callouts: practical · mistake · meal-prep · shopping · science.

## Editorial authority (locked)
Editor-in-Chief (`EDITOR.md`) = QA Stage 3. Accuracy first · Speed last.  
Weak → rewrite whole; generic recipe → replace; crowded → redesign.  
Nothing enters the book without full `QA_GATE.md` pass.

## Visual components (12)
Cover · TOC · Chapter divider · Recipe · Dessert (+texture/sweetness/freezer) · Ice cream · Food ref · Daily plan · Restaurant (best/good/limit) · Tip · Warning · Science  
CSS: `styles/components.css` · Showcase: `styles/components-showcase.html`  
**Max 2 major cards / page** · shared radius/borders · chapter always new page

## Templates
`styles/components/` → `cover.html` · `toc-structure.html` · `section-divider.html` · `chapter.html` · `recipe-card.html` · `dessert-card.html` · `ice-cream-card.html` · `food-card.html` · `meal-day.html` · `restaurant-card.html` · `tip-box.html` · `week-progress-check.html` · QA md files

## Architecture rules
New page per major section · identical structures · no empty pages · no oversized tables · no repeated content · interactive TOC + PDF bookmarks

## Quality gate (authoritative)
Ship only via [`QA_GATE.md`](./QA_GATE.md) + [`QA_OPS.md`](./QA_OPS.md) + [`build/PRE_EXPORT_CHECKLIST.md`](./build/PRE_EXPORT_CHECKLIST.md).  
Sequence: Technical → Scientific → Editorial → Design → Consistency → Final.  
Also: Recipe Review · Meal Plan Review · Accessibility · Final Book Review.  
Release needs separate Editorial · Scientific · Design approvals. Never approve “acceptable.”

## Acceptance / Release (from QA_GATE)
- [ ] Every chapter / recipe / meal plan approved
- [ ] TOC · PDF bookmarks · interactive links verified
- [ ] References verified · accessibility pass
- [ ] No duplicates · no placeholders · no unfinished sections
- [ ] Editorial + Scientific + Design approvals complete
