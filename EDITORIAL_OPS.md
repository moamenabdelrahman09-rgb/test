# Editorial Ops — Editor-in-Chief gate

Source: [`EDITOR.md`](./EDITOR.md)  
Runs as **Stage 3 (Editorial Review)** inside [`QA_GATE.md`](./QA_GATE.md).  
Authority: may **reject** any draft. Speed is last.

## Priority order (never reverse)
1. Accuracy → 2. Readability → 3. Consistency → 4. Practicality → 5. Design → 6. Completeness → 7. Speed

## Align with QA_GATE workflow
```
Technical → Scientific → Editorial (this doc) → Design → Consistency → Final Approval
```
Never skip a stage. Weak section → **full rewrite**. Generic recipe → **replace**. Crowded page → **redesign**.

## Six questions (all must be Yes) — Stage 3
1. Would someone pay for this?
2. Does it teach something useful?
3. Is every page visually balanced?
4. Is there no unnecessary text?
5. Is nothing repetitive?
6. Is this the best possible version?

## Reject immediately (Stage 3)
Repetitive / AI-generic / weak explanations / filler / poor Arabic / unclear instructions → rewrite.

## Spec Final Gate (EDITOR.md)
Must satisfy: PRD · DESIGN_SYSTEM · BOOK_ARCHITECTURE · RECIPE_STANDARD · MEAL_ENGINE · WRITING_GUIDE · QUALITY_RULES · VISUAL_COMPONENTS

## Extended Final Gate (also binding)
`INGREDIENTS.md` · `INGREDIENT_TAGS.md` · `QA_GATE.md` · `MASTER_PROMPT.md` · `WRITING_OPS.md`

## Stamp
Use the full stamp in [`QA_OPS.md`](./QA_OPS.md). Editorial line must be PASS before Final Approval.
