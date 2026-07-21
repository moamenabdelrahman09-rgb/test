# WEEK QA — الأسبوع 08

**Library:** v1.1 FROZEN · **Engine:** MEAL_ENGINE · **Contract:** DAY_CARD_CONTRACT

**Result:** PASS

## Day macro table
| Day | Global | kcal | P | Fat | Fiber | Breakfast | Lunch | Dinner | Morn | Aft | Eve |
|----:|-------:|-----:|--:|----:|------:|-----------|-------|--------|------|-----|-----|
| 01 | 50 | 1960 | 184 | 61 | 26 | `BRK-008` | `LUN-016` | `DIN-033` | `PRD-002` | `SNK-017` | `PRD-011` |
| 02 | 51 | 1953 | 181 | 64 | 29 | `BRK-016` | `LUN-006` | `DIN-034` | `SNK-022` | `SNK-023` | `DST-034` |
| 03 | 52 | 1957 | 183 | 60 | 27 | `BRK-021` | `LUN-035` | `DIN-035` | `SNK-022` | `SNK-005` | `SNK-007` |
| 04 | 53 | 1957 | 181 | 65 | 29 | `BRK-025` | `LUN-019` | `DIN-036` | `SNK-012` | `SNK-017` | `DST-010` |
| 05 | 54 | 1972 | 175 | 64 | 33 | `BRK-006` | `LUN-013` | `DIN-037` | `SNK-007` | `SNK-011` | `SNK-017` |
| 06 | 55 | 1969 | 182 | 70 | 34 | `BRK-010` | `LUN-005` | `DIN-038` | `SNK-017` | `SNK-017` | `DST-021` |
| 07 | 56 | 1958 | 184 | 62 | 35 | `BRK-011` | `LUN-024` | `DIN-039` | `SNK-010` | `SNK-017` | `SNK-017` |

## Variety check
- Unique breakfasts in week: PASS (7/7)
- Unique lunches in week: PASS (7/7)
- Unique dinners in week: PASS (7/7)
- Office-friendly lunches on weekdays (D1–D5): see day cards
- Dessert not consecutive: PASS

## Overall: PASS

_Note: kcal/Protein from recipe-index v1.1; Fat/Fiber/Carb from recipe-card sums (2026-07-15)._
