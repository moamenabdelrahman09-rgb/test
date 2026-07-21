# Meal Day Presentation — Phase VI

Maps `part-05-8-week-program/week-*/days/day-*.md` → `.meal-day` / `.meal-day-md`.

## Page structure

1. **Header** — Day number · Week · Plan ID (`p5-wWW-dDD`)  
2. **Goal line** — one short sentence  
3. **Daily totals table** — kcal · P · C · F · Fiber · Water (accent stripe)  
4. **Slots** — Breakfast → … → Evening (each as `.meal-slot`)  
5. **Index verification** — compact caption table  
6. **DAY QA** — optional print; can collapse to icon checklist in PDF  

## Rules

- One day = one page (or two if long notes — prefer one)  
- Recipe references = IDs only (link to recipe card bookmark)  
- Do not paste full ingredient lists again on the day page  
- Water goal always visible in totals  

## Class wrap

```html
<article class="meal-day meal-day-md" dir="rtl" id="p5-w01-d01">…</article>
```
