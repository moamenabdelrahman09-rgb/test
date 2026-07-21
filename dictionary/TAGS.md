# Official tags — quick index

Source of truth: [`../INGREDIENT_TAGS.md`](../INGREDIENT_TAGS.md)  
**Only tags from that file may be used.** Do not invent tags.

## Recipe required set (§15)
Every recipe must have exactly/at least:
1. Meal-use (Breakfast / Lunch / Dinner / Snack / Dessert / …)
2. Difficulty (`Easy` | `Medium` | `Advanced`)
3. Cost (`Budget` | `Moderate Cost` | `Premium`)
4. Availability (`Saudi Available` | `Egypt Available` | `GCC Available` | …)
5. Cooking method (`Stovetop` | `Air Fryer` | `Grill` | …)
6. Recipe role (`Core Recipe` | `Optional Recipe` | `Backup Recipe` | …)

Main meals also need:
- one **primary** protein-source tag (`Chicken`, `Beef`, `Tuna`…)
- carb-source tag when applicable (`Rice`, `Tortilla`…)
- allergen tags when relevant (`Contains Eggs`, `Contains Gluten`…)

## Meal Engine query tags
`Office Friendly` · `Emergency Meal` · `Quick` · `Fast` · `Meal Prep` · `Freezer Friendly` ·  
`Protein Target Support` · `Fiber Target Support` · `Busy Workday` · `Weekend Meal` · `Restaurant Day` ·  
Protein rotation via §10 · Carb rotation via §11

## Contradictions to reject
- `High Protein` + `Low Protein`
- `Budget` + `Premium`
- `Dairy Free` + `Contains Dairy`
- `Easy` + `Advanced`
- `No Cook` + `Oven` / `Grill` / `Stovetop` (unless only finishing)
- Invented tags not in `INGREDIENT_TAGS.md`

## Cost Tier mapping (ingredients)
| INGREDIENTS.md Cost Tier | Official tag |
|--------------------------|--------------|
| Budget / Low | `Budget` |
| Medium | `Moderate Cost` |
| Premium / High | `Premium` |
