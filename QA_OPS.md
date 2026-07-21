# QA Ops — how to run `QA_GATE.md`

Source of truth: [`QA_GATE.md`](./QA_GATE.md)  
Editorial judgment: [`EDITOR.md`](./EDITOR.md) · Quality rules: [`QUALITY_RULES.md`](./QUALITY_RULES.md)

## Deliverable sequence (mandatory)
1. Technical → 2. Scientific → 3. Editorial → 4. Design → 5. Consistency → 6. Final Approval  
Any fail → **REJECTED** → revise (do not patch around a failed stage).

Apply also when relevant: **Recipe Review** (§4) · **Meal Plan Review** (§5) · **Accessibility** (§8) · **Final Book Review** (§9) before PDF export.

## Artifact checklists (run inside the stages)
| Artifact | Use with |
|----------|----------|
| Chapter / page | Stage 1–3, 6–8 · `page-writing-qa.md` · `EDITORIAL_OPS.md` six questions |
| Recipe | Stage 4 + Sci/Edit/Design · `recipe-qa.md` · `recipe-metadata.yaml` · dictionary IDs |
| Day plan | Stage 5 · `DAY_QA.md` · `VARIETY_LOG.md` · tags `Office Friendly` etc. |
| Ingredient | `INGREDIENT_QA.md` before any recipe uses a new ID |
| References | `references/SOURCE_POLICY.md` during Scientific Review |

## Sign-off stamp (per chapter / recipe batch / week)
```
QA_GATE STATUS
Artifact: _______________
1 Technical:     PASS / FAIL  ____
2 Scientific:    PASS / FAIL  ____
3 Editorial:     PASS / FAIL  ____
4 Design:        PASS / FAIL  ____
5 Consistency:   PASS / FAIL  ____
6 Final:         APPROVED / REJECTED
Recipe Review (§4) if applicable: PASS / N/A
Meal Plan Review (§5) if applicable: PASS / N/A
Accessibility (§8): PASS / FAIL
Reviewer(s): _______________ Date: ________
Notes: _______________
```

## Release (publication)
Only when `QA_GATE.md` Release Criteria are all checked — including separate Editorial · Scientific · Design approvals.
