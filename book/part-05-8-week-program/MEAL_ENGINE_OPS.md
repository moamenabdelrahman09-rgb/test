# Meal Engine — Operations (how to assemble days)

Source: [`MEAL_ENGINE.md`](../../MEAL_ENGINE.md)  
Recipes only from: [`part-04-recipes/RECIPE_REGISTRY.md`](../part-04-recipes/RECIPE_REGISTRY.md)  
Tags only from: [`INGREDIENT_TAGS.md`](../../INGREDIENT_TAGS.md)

## Assembly algorithm (manual / authoring)
1. Pick **approved recipe IDs** only — never invent a meal.
2. Filter by official tags (see table below) — never invent labels.
3. Fill slots: Breakfast → Morning snack (opt) · Lunch → Afternoon snack → Dinner → Evening snack (opt).
4. Sum macros to hit daily window.
5. Check protein per meal ≈ **30–50 g** (spread, don’t stack).
6. Apply variety windows (below) using protein/carb **source tags**.
7. Add ≥1 substitution per meal (same kcal/protein ballpark).
8. Run daily QA checklist.

## Tag-driven selection
| Need | Require tags |
|------|----------------|
| Office lunch | `Office Friendly` + `Lunch` / `Main Meal` |
| Emergency swap | `Emergency Meal` and/or `Quick` |
| Batch cook | `Meal Prep` · prefer `Freezer Friendly` |
| Protein rotation | one of `Chicken` `Turkey` `Beef` `Lamb` `Fish` `Seafood` `Tuna` `Eggs` `Dairy Protein`… |
| Carb rotation | `Rice` `Potatoes` `Bread` `Tortilla` `Oats` `Pasta` `Legumes`… |
| Busy weekday | `Busy Workday` or `Fast` / `Quick` |
| Hit protein | prefer `Protein Target Support` |
| Hit fiber | prefer `Fiber Target Support` |
| Core rotation | `Core Recipe` |

## Daily nutrition window
| Metric | Min | Max |
|--------|-----|-----|
| Calories | 1950 | 2050 |
| Protein (g) | 175 | 185 |
| Fat (g) | 55 | 70 |
| Fiber (g) | 25 | 35 |
| Carbs (g) | — | fill to land calories |
| Water | 3+ L | — |

Personalization (PRD): ~2000 kcal · ~180 g protein · male · office · Saudi/GCC ingredients.

## Fat/Fiber source note (publication)

Day-header Fat/Fiber are summed from recipe cards (Arabic nutrition table / `F·Fiber` / `Total` / `Per serving`). Legacy cards without F/Fiber used category mid estimates only if parsing failed — headers never keep «منتصف نافذة» placeholders. See `PHASE5_VALIDATION.md`.

## Variety guards (hard)
| Slot | No repeat within |
|------|------------------|
| Breakfast | 7 consecutive days |
| Lunch | 10 consecutive days |
| Dinner | 10 consecutive days |
| Dessert | not on consecutive days |

Rotate proteins via §10 tags: `Chicken` · `Beef` · `Fish` · `Tuna` · `Eggs` · `Dairy Protein`…  
Rotate carbs via §11 tags: `Rice` · `Potatoes` · `Bread` · `Tortilla` · `Oats` · `Pasta` · `Legumes`…

## Day identity
Two days must not be the same plan with tiny swaps. If only one snack differs — rewrite the day.

## Protein distribution target
Aim **30–50 g protein** at Breakfast, Lunch, Dinner (snacks fill the gap to 175–185 g total).

## Emergency meals (`emergency/`)
Must carry `Emergency Meal` and/or `Quick`. Scenarios: missed breakfast · no-cook · late work · grocery shortage.

## Cheat meal
Max **1 flexible meal / week**. Provide portion guidance + next-day recovery (no starvation / punishment).

## Restaurant swap
May replace **one** lunch or dinner. Rebuild remaining slots so the day still hits the nutrition window.

## Weekly package (every week-XX folder)
| File | Required |
|------|----------|
| `days/day-01.md` … `day-07.md` | 7 plans |
| `shopping-list.md` | weekly list |
| `meal-prep.md` | batch size · storage · freezer · reheat |
| `progress-check.md` | weight · waist · energy · hunger · adherence · notes |
| `weekly-notes.md` | free notes / cheat / restaurant flags |

## Tracking sheets
- [`VARIETY_LOG.md`](./VARIETY_LOG.md) — last used recipe IDs per slot
- [`DAY_QA.md`](./DAY_QA.md) — daily pass checklist
