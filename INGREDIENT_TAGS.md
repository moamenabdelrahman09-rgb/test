# INGREDIENT_TAGS.md

# Ingredient Tag System

## Purpose

This document defines the official tag system for ingredients, recipes, and meal plans.

Tags help Cursor classify content consistently and allow the Meal Engine to select suitable recipes without guessing.

Only tags from this document may be used.

Do not invent new tags unless this file is updated first.

---

# 1. Nutrition Tags

## High Protein
Use when the ingredient or recipe provides a strong protein contribution.

## Moderate Protein
Use when protein is present but not the main nutritional feature.

## Low Protein
Use when protein contribution is minimal.

## Low Fat
Use when fat content is relatively low for the category.

## Moderate Fat
Use when fat content is moderate.

## High Fat
Use when fat is a major calorie source.

## Low Carb
Use when carbohydrate content is low.

## Moderate Carb
Use when carbohydrates are present in moderate amounts.

## High Carb
Use when carbohydrates are a major calorie source.

## High Fiber
Use when fiber content is meaningfully high.

## Low Calorie
Use when the ingredient or recipe is low in calories relative to its category.

## Calorie Dense
Use when small portions provide high calories.

## High Sodium
Use when sodium may require caution.

## Low Sodium
Use when sodium is naturally or deliberately low.

---

# 2. Meal Use Tags

## Breakfast
Suitable for breakfast.

## Lunch
Suitable for lunch.

## Dinner
Suitable for dinner.

## Snack
Suitable as a snack.

## Dessert
Suitable as a dessert.

## Ice Cream
Frozen dessert or ice cream recipe.

## Sauce
Sauce, dip, or dressing.

## Drink
Beverage or shake.

## Side Dish
Used as a side rather than a full meal.

## Main Meal
Can serve as a complete main meal.

---

# 3. Practicality Tags

## Quick
Total active preparation time is 10 minutes or less.

## Fast
Total preparation and cooking time is 20 minutes or less.

## Meal Prep
Suitable for batch cooking.

## Office Friendly
Easy to transport and eat at work.

## Emergency Meal
Can be prepared with minimal time and equipment.

## No Cook
Requires no cooking.

## One Pan
Prepared using one pan or tray.

## One Pot
Prepared using one pot.

## Freezer Friendly
Can be frozen without major quality loss.

## Fridge Friendly
Maintains good quality in the refrigerator.

## Travel Friendly
Suitable for travel or transport.

## Beginner Friendly
Suitable for basic cooking skill.

---

# 4. Cooking Method Tags

## Air Fryer

## Oven

## Grill

## Stovetop

## Microwave

## Blender

## Boiled

## Steamed

## Baked

## Roasted

## Chilled

## Frozen

## No Bake

---

# 5. Budget Tags

## Budget
Low-cost ingredients commonly available.

## Moderate Cost
Average-cost ingredients.

## Premium
Higher-cost ingredients or specialty products.

---

# 6. Availability Tags

## Saudi Available
Commonly available in Saudi Arabia.

## Egypt Available
Commonly available in Egypt.

## GCC Available
Commonly available across GCC countries.

## Supermarket Standard
Available in most major supermarkets.

## Specialty Item
May require a specialty store or online purchase.

---

# 7. Dietary Tags

## Halal

## Vegetarian

## Pescatarian

## Dairy Free

## Gluten Free

## Nut Free

## Egg Free

## Contains Dairy

## Contains Gluten

## Contains Nuts

## Contains Eggs

Do not assign allergen-free tags unless the recipe truly qualifies.

---

# 8. Texture Tags

## Crispy

## Creamy

## Crunchy

## Soft

## Chewy

## Juicy

## Light

## Rich

## Thick

## Smooth

---

# 9. Flavor Tags

## Savory

## Sweet

## Spicy

## Mild

## Smoky

## Garlic

## Lemon

## Chocolate

## Vanilla

## Fruity

## Nutty

## Coffee

## Caramel

---

# 10. Protein Source Tags

Use exactly one primary protein-source tag where applicable.

## Chicken

## Turkey

## Beef

## Lamb

## Fish

## Seafood

## Tuna

## Eggs

## Dairy Protein

## Whey Protein

## Legume Protein

## Mixed Protein

---

# 11. Carbohydrate Source Tags

Use one or more where relevant.

## Rice

## Potatoes

## Sweet Potatoes

## Bread

## Tortilla

## Oats

## Pasta

## Legumes

## Fruit

## Low Carb Base

---

# 12. Recipe Role Tags

## Core Recipe
Approved for normal meal-plan rotation.

## Optional Recipe
May be used occasionally.

## Flexible Meal
Designed for adaptable or restaurant-style days.

## Treat Recipe
Controlled dessert or indulgent option.

## Backup Recipe
Used when time or ingredients are limited.

## Restaurant Alternative
Homemade alternative to a restaurant meal.

---

# 13. Meal Engine Selection Tags

The Meal Engine may use these tags to build daily plans.

## Protein Target Support
Meaningfully helps the day reach the protein target.

## Fiber Target Support
Meaningfully helps the day reach the fiber target.

## Fat Balance Support
Useful when the day is too low in fat.

## Carb Balance Support
Useful when the day is too low in carbohydrates.

## Low Appetite Day
Easy to consume when appetite is low.

## High Hunger Day
High volume and filling.

## Busy Workday
Designed for limited time.

## Weekend Meal
More suitable for relaxed cooking time.

## Restaurant Day
Designed to balance a restaurant meal.

---

# 14. Difficulty Tags

## Easy
Basic technique, few ingredients, low risk of failure.

## Medium
Requires several steps or moderate timing.

## Advanced
Requires precise technique, longer preparation, or multiple components.

Difficulty must be assigned using the definitions above.

---

# 15. Tagging Rules

- Use only tags listed in this document.
- Use the minimum number of tags needed.
- Do not assign contradictory tags.
- Do not tag everything as High Protein.
- Do not use flavor or texture tags unless they genuinely apply.
- Every recipe must include:
  - one meal-use tag
  - one difficulty tag
  - one cost tag
  - one availability tag
  - one cooking-method tag
  - one recipe-role tag
- Every main meal should include:
  - one primary protein-source tag
  - one carbohydrate-source tag where applicable
- Every recipe must include allergen tags where relevant.

---

# 16. Recipe Metadata Example

```yaml
Recipe ID: BRK-001
Title: High-Protein Chicken Egg Wrap

Tags:
  - Breakfast
  - Main Meal
  - High Protein
  - Fast
  - Office Friendly
  - Stovetop
  - Moderate Cost
  - Saudi Available
  - Chicken
  - Eggs
  - Tortilla
  - Savory
  - Beginner Friendly
  - Core Recipe
  - Protein Target Support
  - Contains Eggs
  - Contains Gluten
```

---

# 17. Validation Checklist

Before approving tags, verify:

□ All tags exist in this document

□ No contradictory tags

□ Meal-use tag included

□ Difficulty tag included

□ Cost tag included

□ Availability tag included

□ Cooking-method tag included

□ Recipe-role tag included

□ Protein-source tag included when applicable

□ Carb-source tag included when applicable

□ Allergen tags are accurate

□ Tags help the Meal Engine make useful decisions
