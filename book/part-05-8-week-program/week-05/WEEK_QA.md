# WEEK QA — الأسبوع 05

**Library:** v1.1 FROZEN · **Engine:** MEAL_ENGINE · **Contract:** DAY_CARD_CONTRACT

**Result:** PASS

## Day macro table
| Day | Global | kcal | P | Fat | Fiber | Breakfast | Lunch | Dinner | Morn | Aft | Eve |
|----:|-------:|-----:|--:|----:|------:|-----------|-------|--------|------|-----|-----|
| 01 | 29 | 1962 | 178 | 70 | 30 | `BRK-006` | `LUN-005` | `DIN-011` | `SNK-013` | `SNK-017` | `SNK-030` |
| 02 | 30 | 1956 | 184 | 66 | 33 | `BRK-007` | `LUN-012` | `DIN-019` | `SNK-012` | `SNK-007` | `DST-021` |
| 03 | 31 | 2005 | 185 | 61 | 33 | `BRK-009` | `LUN-013` | `DIN-031` | `SNK-019` | `SNK-017` | `PRD-003` |
| 04 | 32 | 1951 | 180 | 67 | 28 | `BRK-010` | `LUN-034` | `DIN-014` | `SNK-019` | `PRD-011` | `DST-003` |
| 05 | 33 | 1955 | 178 | 60 | 33 | `BRK-011` | `LUN-027` | `DIN-016` | `SNK-018` | `SNK-007` | `SNK-017` |
| 06 | 34 | 1979 | 185 | 60 | 31 | `BRK-012` | `LUN-020` | `DIN-017` | `SNK-025` | `SNK-017` | `DST-015` |
| 07 | 35 | 1985 | 183 | 63 | 35 | `BRK-013` | `LUN-019` | `DIN-018` | `SNK-013` | `SNK-016` | `SNK-016` |

## Variety check
- Unique breakfasts in week: PASS (7/7)
- Unique lunches in week: PASS (7/7)
- Unique dinners in week: PASS (7/7)
- Office-friendly lunches on weekdays (D1–D5): see day cards
- Dessert not consecutive: PASS

## Overall: PASS

_Note: kcal/Protein from recipe-index v1.1; Fat/Fiber/Carb from recipe-card sums (2026-07-15)._
