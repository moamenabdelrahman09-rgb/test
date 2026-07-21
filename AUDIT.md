# Phase 1 — Audit

Per `MASTER_PROMPT.md` Phase 1. **Awaiting your approval before Phase 2.**

Note on scope: there is no pre-existing handbook manuscript to audit — Project Atlas was built from scratch through the specs (PRD → Design → Architecture → Recipe Standard → Meal Engine → Writing Guide → Quality Rules → Visual Components). So this audit reviews the **current foundation** (specs + scaffolded structure) rather than inventing findings about content that doesn't exist yet, per Quality Rule 2 (never invent).

---

## Strengths

- All 7 required specs + Visual Components are locked, consistent, and cross-referenced (`PROJECT.md` is the live index).
- Book architecture already matches `BOOK_ARCHITECTURE.md` exactly: Front Matter → 7 Parts → Back Matter, folders scaffolded with stable IDs (`book/MANIFEST.md`).
- Design system is implemented as real CSS (`styles/tokens.css`, `styles/book.css`, `styles/components.css`), not just described — previewable in a browser today.
- Recipe card, meal-day, chapter, and 12 visual components all have working HTML templates that already encode the mandatory field order (no guesswork left for authors).
- Quality gate (`QA_GATE.md`) and per-artifact checklists (recipe / day / writing) exist *before* any content was written — QA is built into the pipeline, not bolted on after.
- Meal Engine has enforcement scaffolding (`VARIETY_LOG.md`, `DAY_QA.md`) ready to catch repeat-day and variety violations as soon as days are authored.

## Weaknesses

- **Zero actual content exists.** Recipe registry is 0/350. All 56 day files are placeholders. No chapter prose has been written. This is a specification + scaffold, not a draft handbook yet.
- No real photography — every image reference is `REPLACE.jpg`. Photography sourcing/production isn't addressed by any spec (Rule 7 requires "no AI artifacts, no watermarks" but doesn't say where images come from).
- No references have been collected yet (`references/SOURCE_POLICY.md` defines the *policy*, but the `references/` folder is empty).
- Font is loaded from Google Fonts via CDN in `book.css` — fine for on-screen preview, but a print-ready/offline PDF pipeline will need the font embedded or self-hosted.
- No defined PDF export tool/pipeline yet (e.g., wkhtmltopdf, Prince, Paged.js, WeasyPrint) — `DESIGN_SYSTEM.md` requires PDF bookmarks + interactive TOC, which constrains which tool can be used, but none is chosen.
- No personalization mechanism beyond the static PRD numbers (2000 kcal / 180 g protein) — fine for a single-reader book, but nothing double-checks recipe/day math actually lands in that window since no math has been done yet.

## Missing sections (vs. BOOK_ARCHITECTURE.md)

All 25+ chapters and 14 recipe categories are scaffolded as empty folders — none are missing structurally, but **all are missing content**:
- Front matter copy (welcome, how-to-use, copyright text)
- All Part I–III chapter bodies (science, macros, food guide, shopping, prep)
- All 350 minimum recipes across 13 categories
- All 56 daily plans, 8 shopping lists, 8 meal-prep guides, 8 progress checks
- Part VI (restaurant/fast food/coffee/cheat/travel) and Part VII (tips/plateau/supplements/hydration/sleep/tracker/FAQ) content
- Glossary, references, index (back matter)

## Duplicate sections

None found — no content exists yet to duplicate. This will be actively guarded going forward via `VARIETY_LOG.md` (meal plan) and `RECIPE_REGISTRY.md` (recipe uniqueness) as content is added.

## Layout issues

- None observed in the built templates against `DESIGN_SYSTEM.md` / `VISUAL_COMPONENTS.md` (verified via `styles/preview.html` and `styles/components-showcase.html`).
- One open risk: the "max two major cards per page" rule (`VISUAL_COMPONENTS.md` Global Rules) is enforced only by an authoring convention (`.page-cards` wrapper) — it is not automatically checked. This should be a manual QA step until/unless we adopt a paginated renderer (Paged.js) that can flag overflow.

## Improvement plan (proposed, pending your approval)

1. **Phase 2 — Architecture deliverable next**: produce the final numbered TOC with estimated page counts per chapter/recipe/day, and the PDF bookmark tree, directly from `book/MANIFEST.md`.
2. **Pick the PDF pipeline now** (before Phase 6) so page-break/print CSS decisions in `styles/book.css` stay compatible — recommend Paged.js or Prince for CSS-based pagination with bookmark support.
3. **Decide the photography sourcing approach** (stock library vs. commissioned shoot vs. placeholder-then-replace) before Phase 4, since every recipe needs one hero image.
4. **Self-host the Arabic font** for the print build instead of the CDN `@import`, to guarantee offline/print reliability.
5. **Start content in the phase order the Master Prompt requires**: Phase 3 (chapters, one at a time) → Phase 4 (recipes) → Phase 5 (56-day plan) → Phase 6 (publishing pass) → Phase 7 (QA) → export.

---

**This is Phase 1. Per `MASTER_PROMPT.md`, I stop here and wait for your approval (or edits) before starting Phase 2 — Architecture.**
