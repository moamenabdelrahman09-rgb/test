# Ingredient Dictionary — Project Atlas

Source of truth: [`../INGREDIENTS.md`](../INGREDIENTS.md)

## Rules (locked)
- Every recipe / meal plan / nutrition calc uses **only** IDs from this dictionary.
- Recipes reference **canonical Display Name + ID** — never aliases.
- Nutrition is per **100 g** (or stated otherwise) · Raw vs Cooked never mixed in one entry.
- Edible amounts in recipes always display in **grams**.
- Never invent nutrition values (USDA / NCCDB / national databases).
- Tags: **only** from [`../INGREDIENT_TAGS.md`](../INGREDIENT_TAGS.md) — see [`TAGS.md`](./TAGS.md).

## ID convention
| Prefix | Category |
|--------|----------|
| `CH` | Poultry (Chicken…); example `CH001` |
| `BF` | Beef |
| `LM` | Lamb |
| `FS` | Fish |
| `SF` | Seafood |
| `EG` | Eggs |
| `DY` | Dairy |
| `LG` | Legumes |
| `RC` | Rice |
| `PA` | Pasta |
| `BR` | Bread |
| `PT` | Potatoes |
| `VG` | Vegetables |
| `FR` | Fruits |
| `NT` | Nuts |
| `SD` | Seeds |
| `OL` | Oils |
| `SC` | Sauces |
| `HB` | Herbs |
| `SP` | Spices |
| `SW` | Sweeteners |
| `DR` | Drinks |
| `SU` | Supplements |

Format: `{PREFIX}{3-digit}` e.g. `CH001`, `DY012`.

## Files
| Path | Role |
|------|------|
| [`REGISTRY.md`](./REGISTRY.md) | Master index of all approved IDs |
| [`entries/`](./entries/) | One YAML/MD file per ingredient |
| [`INGREDIENT_QA.md`](./INGREDIENT_QA.md) | Pre-add checklist |

## Status
Entries approved: see `REGISTRY.md` (starts with `CH001` from the spec example).
