# PRODUCTION_RULES.md — Recipe Library (locked)

**Status:** LOCKED · Applies to every recipe from this point forward  
**Scope:** Part IV recipe library · overrides any prior “estimate” practice

---

## 1. Nutrition — no estimates

1. Calories and macros **must** be calculated from the canonical ingredient dictionary:
   - [`dictionary/REGISTRY.md`](./dictionary/REGISTRY.md)
   - [`dictionary/MASTER.md`](./dictionary/MASTER.md) (per-100 g table)
   - individual [`dictionary/entries/{ID}.md`](./dictionary/entries/) when present
2. Dictionary values must cite a verified source: **USDA FoodData Central** (preferred), NCCDB, national food composition DB, or a **verified product label** (supplements/branded items only).
3. If an ingredient is missing → **add it to the dictionary first** (ID · Arabic/EN · Raw/Cooked · per-100 g · source) → then use it in the recipe.
4. **Forbidden:** “تقدير” · “≈ from common refs” · copying macros from a similar recipe · inventing numbers.
5. Each recipe must show a **nutrition worksheet**: ingredient ID · grams · contribution · recipe totals · per-serving totals.

### Calculation (same as NUTRITION_METHOD)

`contrib = dictionary_per_100g × (grams / 100)` → sum → ÷ servings · round kcal whole · macros whole g (≥10) else 1 decimal.

Use the matching **Raw/Cooked** row. Never mix states.

---

## 2. Recipe ID

- Every recipe has a unique ID: `CAT-NNN` (e.g. `ARF-001`).
- One Markdown file per recipe · ID appears in the filename region and the H1.

---

## 3. Mandatory recipe sections (order)

1. Hero image placeholder  
2. Recipe metadata (ID · name AR/EN · category · servings)  
3. Official tags (from `INGREDIENT_TAGS.md` only)  
4. Difficulty  
5. Cost (`Budget` · `Moderate Cost` · `Premium`)  
6. Active time  
7. Total time  
8. Equipment  
9. Ingredients (grams + dictionary ID + Raw/Cooked)  
10. Instructions (numbered)  
11. Nutrition (worksheet + per-serving table)  
12. Storage  
13. Reheating  
14. Meal Prep  
15. Chef Tips  
16. Substitutions (dictionary IDs only)

---

## 4. Category execution order (remaining)

| Step | Category | Min | Status |
|------|----------|----:|--------|
| 1 | Air Fryer (`ARF`) | 25 | PASS |
| 2 | Grill (`GRL`) | 20 | PASS |
| 3 | Egyptian (`EGY`) | 30 | PASS |
| 4 | Saudi (`SAU`) | 20 | PASS |
| 5 | Healthy Sauces (`SAUCE`) | 20 | PASS |
| 6 | Healthy Desserts (`DST`) | 40 | PASS |
| 7 | Healthy Ice Cream (`ICE`) | 20 | PASS |
| 8 | Protein Drinks (`PRD`) | 15 | PASS |

**Library minimums (all 14 categories):** met.  
**Follow-up (not blocking mins):** recalculate BRK–SOP against dictionary; Hero media; Parts V–VII.

After each category: update that category’s `architecture.md` index + QA · update [`book/part-04-recipes/00-library-overview.md`](./book/part-04-recipes/00-library-overview.md).

---

## 5. Forbidden deliverables

No software · no recipe generators · no JSON ingredient DBs · no scripts for content creation. Handbook Markdown + dictionary Markdown only.

---

## 6. Prior recipes (BRK–SOP)

Earlier categories may still contain legacy estimates. They are **not** production-final until re-calculated against this dictionary in a later QA pass. All **new** categories (ARF → PRD) must comply fully.
