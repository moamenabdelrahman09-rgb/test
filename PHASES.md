# Phase tracker — MASTER_PROMPT v2

**Role:** Publishing Director (coordinates Editor · Scientist · Chef · UX Writer · Designer · QA)

**Conflict hierarchy (highest wins):**  
PRD → DESIGN_SYSTEM → BOOK_ARCHITECTURE → RECIPE_STANDARD → MEAL_ENGINE → WRITING_GUIDE → QUALITY_RULES → VISUAL_COMPONENTS → INGREDIENTS → INGREDIENT_TAGS → EDITOR → QA_GATE  

**If conflict remains after that order: STOP · report · wait · never guess.**

Rule: never skip a phase · never generate the whole book at once · wait for approval between phases.

| Phase | Deliverable | Status |
|-------|-------------|--------|
| 0 — Spec review | Missing requirements · contradictions · risks · improvements | ✅ Done (Phase 0 engineering review delivered in chat) — **awaiting formal approval** |
| 1 — Audit | Audit original handbook — report only, no rewrite | ✅ Done — [`AUDIT.md`](./AUDIT.md) — **awaiting approval** |
| 2 — Architecture | Final TOC · PDF bookmarks · page estimate · recipe counts · image counts | ⏳ Blocked on Phase 0 + 1 approval |
| 3 — Content | One chapter at a time · must pass `QA_GATE.md` | ⏳ Not started |
| 4 — Recipes | Canonical ingredients + approved tags · `RECIPE_STANDARD.md` | ✅ Recipe Library **v1.1 FROZEN** (365) · QA CONDITIONAL PASS |
| 5 — Meal plans | 56 days · approved recipes + names only · `MEAL_ENGINE.md` | ✅ Done — 56/56 days · Library v1.1 |
| 6 — Publishing | Apply `DESIGN_SYSTEM.md` + `VISUAL_COMPONENTS.md` | ✅ Done — `book/PUBLICATION_READY_REPORT.md` **PASS** |
| 7 — QA | Full `QA_GATE.md` · reject/rewrite until approved | ✅ **READY FOR PUBLICATION** — `book/FINAL_QA_REPORT.md` · Critical = 0 · Major = 0 |
| Export | One premium Arabic PDF | ✅ `book/export/دليل-خسارة-الدهون-الذكي.pdf` |

## Mandatory files before ANY content
PRD · DESIGN_SYSTEM · BOOK_ARCHITECTURE · RECIPE_STANDARD · MEAL_ENGINE · WRITING_GUIDE · QUALITY_RULES · VISUAL_COMPONENTS · INGREDIENTS · INGREDIENT_TAGS · EDITOR · QA_GATE

## Open blockers (from Phase 0 — must resolve or get approval)
1. Daily snack-slot model (PRD/Design/Architecture vs Meal Engine)
2. Recipe card block count (10 vs 9 vs 15 vs wireframe)
3. TOC page number (Page 2 vs Copyright on page 2)
4. Daily Summary field-set (Water vs Fiber placement)
5. Substitutions vs Alternatives naming
6. Cheat meal vs Restaurant integration stack rule

Until these are decided, Phase 2+ must not invent a resolution (`MASTER_PROMPT` v2: **STOP · report · wait**).
