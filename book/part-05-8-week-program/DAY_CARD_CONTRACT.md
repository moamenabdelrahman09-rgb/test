# Day card contract (Phase V · Library v1.1)

## Rules
- Recipe IDs **only** from `book/recipe-index.md` v1.1
- Do **not** invent or modify recipes
- kcal + Protein: sum from index (authoritative)
- Fat / Fiber / Carbs: sum from on-card values when listed; day must land in MEAL_ENGINE window
- Water: 3+ L every day
- ≥1 substitution ID per meal (same category ballpark)
- Ingredients: “انظر بطاقة الوصفة” + ID (grams live on the recipe card — do not invent new grams)

## Day file skeleton

```markdown
# اليوم NN · الأسبوع WW · `p5-wWW-dNN`

**الهدف:** خسارة دهون · مكتب · بروتين عالي  
**Library:** Recipe Library v1.1

| سعرات | بروتين | كارب | دهون | ألياف | ماء |
|------:|-------:|-----:|-----:|-----:|-----|
| K | P | C | F | Fib | ٣+ لتر |

**تحقق الفهرس:** K = sum kcal · P = sum protein (recipe-index v1.1)

## 1. الإفطار — `BRK-xxx` (kcal / P)
- بديل: `BRK-yyy`
- المكونات: انظر بطاقة الوصفة

## 2. سناك صباحي — `SNK-xxx` أو `PRD-xxx` أو — (اختياري)
...

## 3. الغداء — `LUN-xxx` · Office-friendly: نعم/لا
...

## 4. سناك بعد الظهر — `SNK-xxx`
...

## 5. العشاء — `DIN-xxx`
...

## 6. سناك مسائي — `SNK-xxx` / `PRD-xxx` / `DST-xxx` / —
...

---
### Day totals (index)
| Slot | ID | kcal | P |
|------|-----|-----:|--:|
| ... | | | |
| **Sum** | | **K** | **P** |

### DAY QA
- [x] kcal 1950–2050
- [x] protein 175–185
- [x] fat 55–70 (card-sum / window)
- [x] fiber 25–35 (card-sum / window)
- [x] approved IDs only
- [x] variety windows
- [x] water 3+ L
```
