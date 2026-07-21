# Recipe Card Presentation — Phase VI

**Content:** Recipe Library v1.1 FROZEN — nutrition and IDs must not change.  
**Goal:** One visual language for all 365 Markdown recipes at export.

---

## Print envelope

Wrap each recipe file (or rendered HTML) with:

```html
<article class="recipe-md recipe-card" dir="rtl" id="{RECIPE_ID}">
  …rendered markdown…
</article>
```

Max **2** cards per print page (`.page-cards` rule in `components.css`).

---

## Section → visual band (order for export renderer)

| Order | Detect (Markdown) | Visual |
|------:|-------------------|--------|
| 1 | `> **Hero:**` / `[PLACEHOLDER]` | Hero plate 16:9 |
| 2 | `# ID — Name` | Title |
| 3 | Recipe ID / English name / Servings | Caption meta |
| 4 | Metadata / Difficulty / Cost / Times | Quick-facts grid |
| 5 | Official Tags / وسوم | Pill row |
| 6 | Equipment / الأدوات | Compact list |
| 7 | Ingredients / المكونات | Checklist + grams |
| 8 | Instructions / الخطوات | Numbered steps |
| 9 | Nutrition / القيم / worksheet | Nutrition grid; worksheet optional print appendix |
| 10 | Chef Tips / نصائح | Tip box chef |
| 11 | Storage | Band |
| 12 | Reheating | Band |
| 13 | Meal Prep | Band |
| 14 | Substitutions / بدائل | Band |
| 15 | Common mistakes / related (if present) | Warning / related |

Legacy compact cards (combined Storage/Reheating/Meal Prep line) stay as one band — do not invent missing sections here.

---

## Category extras (add only if fields exist)

- **DST:** texture · sweetness · freezer  
- **ICE:** freeze time · texture tips · blender note  
- **SAUCE:** serving size of sauce · cold-serve note  

---

## Macro strip

Always show at top of card body when kcal/P known:

`سعرات · بروتين · كارب · دهون` from card per-serving (not recalculated).

---

## Typographic rules

- Title Arabic primary; English secondary in caption  
- Recipe ID monospace caption  
- Tables: caption size inside cards  
- RTL body; numeric macros `unicode-bidi: isolate` LTR digits  

---

## QA checklist (publisher)

- [ ] Hero placeholder or image present  
- [ ] Title + ID visible  
- [ ] Macro strip present  
- [ ] Ingredients in grams  
- [ ] Not more than 2 cards/page  
- [ ] No Excel-like worksheet dominating the card face (move worksheet below fold / appendix)
