# INGREDIENTS.md

# Canonical Ingredient Dictionary

## Purpose

This document is the SINGLE SOURCE OF TRUTH for every ingredient used in the handbook.

Every recipe, meal plan and nutrition calculation MUST use ingredients from this dictionary.

Never create duplicate ingredient names.

---

# Ingredient Template

Every ingredient MUST follow this structure.

```yaml
ID:
Display Name:
Arabic Name:
Category:
Primary Protein Source:
Default Unit:
Default Serving:
Calories (100g):
Protein (100g):
Carbs (100g):
Fat (100g):
Fiber (100g):
Raw/Cooked:
Density (if liquid):
Storage:
Freezer Friendly:
Shelf Life:
Meal Prep Friendly:
Cost Tier:
Availability:
Common Aliases:
Common Substitutions:
Notes:
Tags:
```

---

# Categories

- Poultry
- Beef
- Lamb
- Fish
- Seafood
- Eggs
- Dairy
- Legumes
- Rice
- Pasta
- Bread
- Potatoes
- Vegetables
- Fruits
- Nuts
- Seeds
- Oils
- Sauces
- Herbs
- Spices
- Sweeteners
- Drinks
- Supplements

---

# Example

## CH001

Display Name:
Chicken Breast

Arabic Name:
صدر دجاج

Category:
Poultry

Primary Protein Source:
Yes

Default Unit:
grams

Default Serving:
100 g

Nutrition (100 g)

Calories: 165
Protein: 31 g
Carbs: 0 g
Fat: 3.6 g
Fiber: 0 g

Raw/Cooked:
Raw

Storage:
Refrigerator 2 days

Freezer Friendly:
Yes

Shelf Life:
6 months

Meal Prep Friendly:
Excellent

Cost Tier:
Medium

Availability:
Saudi Arabia & Egypt

Aliases:
Chicken Fillet
Boneless Chicken Breast

Substitutions:
Turkey Breast

Tags:
High Protein
Meal Prep
Budget
Low Carb

---

# Naming Rules

- One canonical English name.
- One canonical Arabic name.
- Unlimited aliases.
- Never use aliases in recipes.
- Recipes MUST reference the canonical name only.

---

# Nutrition Rules

- All nutrition values are based on 100 g unless stated otherwise.
- Use verified food composition databases.
- Clearly specify Raw or Cooked values.
- Never mix raw and cooked nutrition in the same entry.

---

# Unit Rules

Preferred units:

- g
- ml
- tsp
- tbsp

Recipes must always display grams for edible ingredients.

---

# Tag System

**Official tags only:** see [`INGREDIENT_TAGS.md`](./INGREDIENT_TAGS.md).  
Do not invent tags. Cost tiers map to: `Budget` · `Moderate Cost` · `Premium`.

---

# Data Sources

Preferred:

- USDA FoodData Central
- NCCDB
- PubMed (when needed)
- National food composition databases

Never invent nutritional values.

---

# QA

Before adding a new ingredient verify:

□ Unique ID
□ Unique name
□ Correct category
□ Verified nutrition
□ Correct unit
□ Correct tags
□ Valid substitutions
□ No duplicate entry
