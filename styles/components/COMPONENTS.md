# Visual components map

Source: [`VISUAL_COMPONENTS.md`](../../VISUAL_COMPONENTS.md)  
Showcase: [`../components-showcase.html`](../components-showcase.html)

| # | Component | Template |
|---|-----------|----------|
| 1 | Cover Page | `cover.html` |
| 2 | Table of Contents | `toc-structure.html` |
| 3 | Chapter Divider | `section-divider.html` |
| 4 | Recipe Card | `recipe-card.html` (+ full RECIPE_STANDARD blocks) |
| 5 | Dessert Card | `dessert-card.html` |
| 6 | Ice Cream Card | `ice-cream-card.html` |
| 7 | Food Reference Card | `food-card.html` |
| 8 | Daily Meal Plan | `meal-day.html` |
| 9 | Restaurant Card | `restaurant-card.html` |
| 10 | Tip Box | `tip-box.html` → `.practical` |
| 11 | Warning Box | `tip-box.html` → `.warning` |
| 12 | Science Box | `tip-box.html` → `.science` |

## Global visual rules
- Consistent spacing · large white space · one type family · one icon style · same radius/borders
- No crowded pages
- **Max two major cards per page** (use `.page-cards` wrapper)
- Every chapter starts on a new page (`.section-divider` / `.chapter`)
- Every component must look like the same premium book
