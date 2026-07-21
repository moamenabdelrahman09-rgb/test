# Phase 2 — Visual Design Report

**Handbook:** دليل خسارة الدهون الذكي  
**Scope:** Design-system verification on `book/export/handbook-composed.html`  
**Date:** 2026-07-15  
**PDF / Paged.js:** not started (per plan)

---

## Status: Phase 2 complete — awaiting visual approval

Reader-facing composed HTML now applies the design system component classes **and** `styles/phase2-reader.css`. No PDF was generated.

---

## Anchor references (inspect these)

| Surface | Anchor | Notes |
|---------|--------|--------|
| Cover | `#fm-cover` | Premium green gradient card · Arabic hierarchy |
| Chapter | `#part-01-foundations-06-profile-goals-chapter` | Opening hero plate · learn/tip boxes · tables |
| Recipe | `#recipe-BRK-001` | Card · quick-facts · dark macro strip · ingredients without dictionary IDs |
| Meal day | `#p5-w01-d01` | Macro grid · separated meal slots · internal day QA removed |

Open: `book/export/handbook-composed.html`  
Local preview used: `http://127.0.0.1:8765/book/export/handbook-composed.html`

---

## Screenshots

Saved under `book/export/phase2-shots/`:

| File | Viewport | Subject |
|------|----------|---------|
| `phase2-cover-desktop.png` | ~1280×900 | Cover |
| `phase2-cover-mobile.png` | ~390×844 | Cover responsive |
| `phase2-chapter-desktop.png` | ~1280×900 | Chapter prose + tip box |
| `phase2-recipe-desktop.png` | ~1280×900 | Recipe card BRK-001 |
| `phase2-mealday-tablet.png` | ~768×900 | Meal-day slots + macros |

---

## Issues found

1. **Previous export was structure-only** — design CSS existed but reader polish was incomplete.  
2. **Internal publishing text leaked** — `PLACEHOLDER`, `dictionary/`, Draft/QA/FROZEN, Phase banners, source-path comments.  
3. **Recipe titles broken** — ingredient loop overwrote `name` → title became last ingredient (e.g. “Cinnamon”). Fixed.  
4. **Cover subtitle contrast** — low-contrast subtitle on dark green. Fixed to explicit white.  
5. **Cover personalization chip** — stretched full width. Fixed to `max-content` pill.  
6. **Chapter dek duplicated** — intro appeared in header *and* body. Fixed.  
7. **Dictionary IDs in ingredients** — reader table now shows humanized names + Arabic state + grams.  
8. **Nutrition worksheets / sources** — removed from reader face.  
9. **Category `architecture.md`** — was ops/Draft indexes; now short category intros (`#cat-breakfast`, …).  
10. **Meal-day DAY QA / index verification** — stripped from reader HTML.  
11. **English recipe names** — hidden on cards.  
12. **Broken substitution bands** — ID→ID notes removed when they only expose dictionary codes.

---

## Fixes applied

| Area | Change |
|------|--------|
| CSS | New `styles/phase2-reader.css` imported via `styles/book.css` |
| Composer | `READER_MODE` in `publish/compose.py` + `publish/reader_mode.py` |
| Cover | Arabic subtitle/personalization · premium gradient · contrast fix |
| Chapters | Silent hero plates · no PLACEHOLDER copy · dek dedupe · tip/warning styles |
| Recipes | Distinct cards · quick-fact badges · macro strip · humanized ingredients · paired `.page-cards` |
| Meal days | Macro grid · slot cards · Office-friendly → مناسب للمكتب · no QA footer |
| Tables | Green header · RTL padding · recipe index slimmed to 5 reader columns |
| Internals | Removed draft/QA/placeholder/dictionary/path/filename leaks from reader HTML |
| Responsive | Rules at 900px and 640px; verified desktop / tablet / mobile |

---

## Remaining visual risks (non-blocking for Phase 2 gate)

| Risk | Severity | Note |
|------|----------|------|
| Hero photography still empty plates | Medium | Styled gradients only — photo pack is Phase later |
| Ingredient names still English USDA labels | Medium | IDs removed; Arabic ingredient names need dictionary localization pass |
| Official Tags still partly English | Low | Intentionally kept as controlled vocabulary (`High Protein`, `Halal`, …) |
| Meal slots link by Recipe ID only | Low | Intentional navigator IDs (`BRK-001`); Arabic names not in day MD |
| Week support tables (progress/shopping) may still show many IDs | Low | Functional for the 8-week program; can soften later |
| Screen search highlight can tint titles orange | n/a | Browser QA artifact only |
| True print pagination / 2-card page breaks | Deferred | Requires Phase 3 Paged.js |

---

## Responsive inspection summary

| Width | Result |
|------:|--------|
| Desktop (~1280) | Cover hierarchy strong; recipe cards readable; tips/tables OK |
| Tablet (~768) | Meal-day macro grid 2–3 columns; slots stack cleanly |
| Mobile (~390) | Cover remains single composition; title scales; chips wrap |

---

## How to re-verify

```text
python publish/compose.py
# open book/export/handbook-composed.html
# jump to #fm-cover · #part-01-foundations-06-profile-goals-chapter · #recipe-BRK-001 · #p5-w01-d01
```

---

## Gate

**Phase 2 deliverables done.**  
Stop here — no Paged.js, no PDF until you approve this visual pass.
