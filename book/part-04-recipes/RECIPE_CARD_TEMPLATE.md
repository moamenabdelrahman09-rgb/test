# RECIPE_CARD_TEMPLATE.md

Use this skeleton for every new recipe (ARF → PRD).

```markdown
# {ID} — {Arabic name}

**Recipe ID:** `{ID}`  
**English name:** {EN}  
**Category:** {Category}  
**Servings:** 1

> **Hero:** [PLACEHOLDER]

## Metadata
| Field | Value |
|-------|-------|
| Difficulty | Easy / Medium / Hard |
| Cost | Budget / Moderate Cost / Premium |
| Active time | X min |
| Total time | Y min |

## Official Tags
`Tag1` · `Tag2` · … (from INGREDIENT_TAGS.md only)

## Equipment
- …

## Ingredients (grams · dictionary IDs)

| ID | Ingredient | State | g |
|----|------------|-------|--:|
| CH001 | Chicken Breast | Raw | 200 |

## Instructions
1. …

## Nutrition (dictionary-calculated)

### Worksheet
| ID | g | kcal | P | C | F | Fiber |
|----|--:|-----:|--:|--:|--:|------:|
| CH001 | 200 | 330 | 62 | 0 | 7.2 | 0 |
| **Total** | | **…** | **…** | **…** | **…** | **…** |

### Per serving
| Servings | Serving weight (g) | kcal | Protein | Carbs | Fat | Fiber |
|--------:|------------------:|-----:|--------:|------:|----:|------:|
| 1 | … | … | … | … | … | … |

**Source:** dictionary/MASTER.md · PRODUCTION_RULES.md

## Storage
…

## Reheating
…

## Meal Prep
…

## Chef Tips
- Flavor:
- Budget:
- Higher protein:
- Lower calorie:

## Substitutions
- {ID} → {ID} (same grams unless noted)
```
