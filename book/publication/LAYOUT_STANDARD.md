# Publication Layout Standard — Phase VI

**Status:** LOCKED for publishing pass  
**Sources:** `DESIGN_SYSTEM.md` · `VISUAL_COMPONENTS.md` · `styles/tokens.css`  
**Scope:** Presentation only — do not rewrite scientific or recipe content.

---

## 1. Page geometry

| Token | Value |
|-------|-------|
| Size | A4 portrait |
| Margins | 20 / 20 / 18 / 18 mm |
| Direction | RTL (`html { direction: rtl }`) |
| Body | 11.5 pt · line-height 1.75 |
| Max content column (screen preview) | 720px |

---

## 2. Typography hierarchy (print)

| Role | Class / Markdown | Size |
|------|------------------|------|
| Book title | `.book-title` / Cover H1 | 40–48 pt |
| Part divider | `.section-divider .section-title` | ~44 pt |
| Chapter H1 | `#` · `.section-title` | 26–30 pt |
| Subsection | `##` · `.subsection-title` | 18–22 pt |
| Card H3/H4 | recipe/food cards | body–subsection |
| Body | paragraphs | 11–12 pt |
| Captions / meta | `.caption` · `.meta` | 9–10 pt |

**One family:** IBM Plex Sans Arabic (+ Noto Sans Arabic fallback).

---

## 3. Color tokens

Primary green `#1f7a4d` · Secondary `#2c2c2c` · Accent orange `#e67a1f` · BG white.

Tables: header primary-soft · alternating `--color-table-alt`.

---

## 4. Chapter layout (content chapters)

```
# عنوان الفصل
optional hero placeholder
---
## ماذا ستتعلم
---
## … body sections …
callouts as blockquotes with **نصيحة/تنبيه/خلاصة**
---
## أهم النقاط
---
## أخطاء شائعة
---
## الخطوة التالية
```

Whitespace: `---` between major blocks. Never stack walls of text without a break every ~2–4 short sections.

---

## 5. Callout mapping

| Markdown signal | Print class |
|-----------------|-------------|
| `> **نصيحة` / Meal Prep Tip | `.tip-box.practical` / `.meal-prep` |
| `> **نصيحة عملية` | `.tip-box.practical` |
| `> **تنبيه` | `.tip-box.warning` |
| `> **خلاصة` / **ملاحظة علمية` | `.tip-box.science` |
| `## ماذا ستتعلم` block | `.tip-box.learn-box` |

RTL: tip border on the **right** (`border-right`).

---

## 6. Recipe card presentation (frozen v1.1 content)

Markdown recipes map to `.recipe-card` without rewriting nutrition:

| Markdown region | Visual component |
|-----------------|------------------|
| Hero `[PLACEHOLDER]` | `.hero` image plate |
| H1 + Recipe ID | `.recipe-title` + caption ID |
| Metadata / Difficulty / Times | `.quick-facts` |
| Official Tags | `.pill` row |
| Ingredients table | `.ingredients` |
| Instructions | `.steps` ol |
| Nutrition worksheet | `.nutrition-block` (collapse worksheet to appendix in print if needed) |
| Storage / Reheating / Meal Prep / Substitutions / Chef Tips | ordered footer bands |

**Print rule:** max **2** major recipe cards per page (`.page-cards`).

Dessert extras when present: texture · sweetness · freezer (DST).  
Ice cream extras: freeze time · texture tips (ICE).

---

## 7. Meal-day presentation

Day Markdown → `.meal-day`:

1. Day title + goal  
2. Daily totals table → `.day-totals` / `.macro-strip`  
3. Slots 1–6 → `.meal-slot`  
4. Index verification table → caption  
5. DAY QA checklist → compact footer (print may hide unchecked noise)

Water always visible.

---

## 8. Tables

- Prefer ≤10 content rows per table for chapter prose.  
- `recipe-index.md` is a reference appendix — print as landscape multi-page or filter by category; do not drop inline as a single chapter table.  
- Alternating rows · consistent padding · no Excel borders.

---

## 9. Navigation

- TOC on contents page with part hierarchy + `---` between parts.  
- Chapter “الخطوة التالية” must link forward when target exists.  
- Part divider pages start every major part (`publication/part-dividers/`).

---

## 10. Part dividers

Each part opens with a full-bleed divider page:

- Part label (accent)  
- Large Arabic title  
- One-line subtitle  
- Thin green→orange graphic bar  

Paths: `book/publication/part-dividers/part-0N.md`

---

## 11. Forbidden (publication)

- Inventing new recipes or macros  
- Changing frozen v1.1 recipe nutrition  
- Excel-like mega grids in body chapters  
- Random font families or purple theme accents  
- Removing RTL

---

## 12. Export gate

PDF export is allowed only when `PUBLICATION_READY_REPORT.md` status = **PASS**.
