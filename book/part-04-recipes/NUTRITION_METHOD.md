# Nutrition calculation method (locked)

Every recipe nutrition number must be **calculated from the canonical dictionary**, never estimated.

**Authority:** [`../PRODUCTION_RULES.md`](../../PRODUCTION_RULES.md) · [`../../dictionary/MASTER.md`](../../dictionary/MASTER.md) · [`../../dictionary/REGISTRY.md`](../../dictionary/REGISTRY.md)

## Method
1. List every ingredient by **dictionary ID + canonical name** and amount in **grams** (oils, sauces, spices, toppings included).
2. Match **Raw/Cooked/RTE** state to the dictionary row.
3. Pull kcal/P/C/F/Fiber per 100 g from MASTER.
4. `contribution = per_100 × grams / 100`.
5. Sum whole recipe → divide by servings.
6. Show **worksheet lines** in the recipe Markdown.
7. Record serving weight (g).

## Rounding
- Calories: nearest whole number  
- Macros: 1 decimal if < 10 g, else whole grams  
- Serving weight: whole grams  

## Forbidden
- Estimates / “≈ from common references”
- Copying macros from a similar recipe
- Using an ingredient not yet in MASTER/REGISTRY
