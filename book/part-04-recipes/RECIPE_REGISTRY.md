# Recipe Registry — Category minimums & progress

Source: [`RECIPE_STANDARD.md`](../../RECIPE_STANDARD.md)  
File naming: `r-{category}-{nnn}-{slug}.html` (or `.md`)  
IDs: `recipe-{category}-{nnn}`

| Category | Folder | Min | Done | Remaining |
|----------|--------|-----|------|-----------|
| Breakfast | `breakfast/` | 30 | 0 | 30 |
| Lunch | `lunch/` | 40 | 0 | 40 |
| Dinner | `dinner/` | 40 | 0 | 40 |
| Snacks | `snacks/` | 30 | 0 | 30 |
| Wraps & Sandwiches | `wraps/` | 20 | 0 | 20 |
| Air Fryer | `air-fryer/` | 25 | 0 | 25 |
| Grill | `grill/` | 20 | 0 | 20 |
| Soups | `soups/` | 15 | 0 | 15 |
| Healthy Egyptian | `egyptian/` | 30 | 0 | 30 |
| Healthy Saudi | `saudi/` | 20 | 0 | 20 |
| Healthy Sauces | `sauces/` | 20 | 0 | 20 |
| Healthy Desserts | `desserts/` | 40 | 0 | 40 |
| Healthy Ice Cream | `ice-cream/` | 20 | 0 | 20 |
| **Total (mandatory)** | | **350** | **0** | **350** |

Optional (architecture): `protein-drinks/` — count separately; still use the same card layout.

## Rules when adding a recipe
1. Copy `styles/components/recipe-card.html`
2. Fill every section — no blanks left as “…”
3. Ingredients in **grams**; mark raw vs cooked
4. Verify nutrition (do not invent)
5. Run QA checklist in `RECIPE_STANDARD.md`
6. Increment **Done** in this table
7. No near-duplicates / identical spice profiles

## Dessert coverage targets (examples to cover over time)
Protein Brownies · Cookies · Cheesecake · Mug Cakes · Pancakes · Donuts · Muffins · Rice Pudding · Muhallabia · Om Ali · Cinnamon Rolls · Yogurt Bowls · Protein Mousse · Fruit · Date desserts

## Ice cream coverage targets
Vanilla · Chocolate · Strawberry · Mango · Banana · Coffee · Pistachio · Oreo-style · Lotus-style · Frozen Greek yogurt · Sorbet
