# Recipe Library QA Report

**Date:** 2026-07-15  
**Library version audited:** v1.0 FROZEN  
**Total recipes scanned:** 366 (v1.0 audit) → **365** after WRP-021 removal (v1.1)  

---

## Verdict (initial audit)

**FAIL** — blocked by duplicate Recipe ID `WRP-012`.

## Verdict (after critical remediation)

**CONDITIONAL PASS → Recipe Library v1.1**

Critical ID clash resolved (`WRP-012` burrito → `WRP-021`).  
Legacy BRK–SOP estimate nutrition + incomplete tags remain as **documented exceptions**, not silent failures.

---

## Summary counts (pre-remediation)

| Severity | Count |
|----------|------:|
| CRITICAL | 1 |
| MAJOR | ~112 (file-level gaps; many overlap) |
| MINOR / Formatting | ~28 |
| INFO | 6 |

---

## Critical findings

### DUP-ID-WRP-012 — RESOLVED for v1.1

| File | Old ID | Action |
|------|--------|--------|
| `wraps/r-012-hummus-chicken-wrap.md` | WRP-012 | Kept |
| `wraps/r-012-chicken-black-bean-burrito.md` | WRP-012 | **→ WRP-021** · file renamed `r-021-chicken-black-bean-burrito.md` |

---

## Major findings (reported — not auto content-rewritten)

1. **Missing tags:** BRK 30/30 · SNK ~20/30 · SOP 14/15 · WRP ~20/21 · SAUCE-011–020 (inline only)
2. **Near-duplicate:** former WRP-012 burrito ↔ WRP-013 (chicken black-bean wraps) — kept distinct; WRP-021 now unique
3. **SAUCE-011–020:** compressed vs full template (equipment / reheating / substitutions gaps)
4. **SOP-006–015:** missing tools and/or بدائل on later cards
5. **Compact BRK:** many lack discrete Hero / Storage / Reheating / Meal Prep / Substitutions headings

**Owner decision for v1.1 freeze:** treat BRK–SOP compact format + missing وسوم as **accepted legacy backlog**, not P0 rewrite, so the 56-day program can proceed on approved IDs.

---

## Minor / formatting findings

- DST-008 fractional servings (2.5) — math consistent
- Category-only soft refs (`` `SNK` ``) — not broken PREFIX-NNN
- SAUCE metadata line form vs table form
- GRL H1 rhetorical punctuation noise

**Formatting-only auto-fixes applied for v1.1:** see `RECIPE_LIBRARY_V1.1_FREEZE.md`.

---

## Nutrition inconsistencies

| Scope | Result |
|-------|--------|
| ARF → PRD worksheet vs per-serving (sampled ICE/PRD/DST/ARF/EGY/SAUCE) | **PASS** (±3 kcal / ±1 g P) |
| BRK → SOP on-card estimates | **INFO** — formal exception |

---

## Duplicate & similarity matrix

| Pair | Type | Status |
|------|------|--------|
| WRP-012 ×2 | CRITICAL ID | Fixed → WRP-012 + WRP-021 |
| WRP-021 ↔ WRP-013 | Near-dup burrito | Open (editorial differentiate later) |
| Exact duplicate Arabic H1 | — | None found |

---

## Per-category QA scores (structural readiness)

| Category | Files | Notes |
|----------|------:|-------|
| Breakfast | 30 | Legacy exception · no وسوم |
| Lunch | 40 | Strong legacy cards |
| Dinner | 40 | Strong legacy cards |
| Snacks | 30 | Partial tags |
| Wraps | 21 | ID fixed · tags weak |
| Soups | 15 | Compact late cards |
| Air Fryer | 25 | Production PASS |
| Grill | 20 | Production PASS |
| Egyptian | 30 | Production PASS |
| Saudi | 20 | Production PASS |
| Sauces | 20 | 011–020 compressed |
| Desserts | 40 | Production PASS |
| Ice Cream | 20 | Production PASS |
| Protein Drinks | 15 | Production PASS |

---

## Formal exception list (legacy BRK–SOP)

1. Dictionary worksheet nutrition rules apply to **ARF → PRD**.
2. **BRK–SOP** freeze with **on-card estimate macros**.
3. Missing legacy وسوم / compact section style = **backlog**, waived for v1.1 program generation.
4. Hero images remain `[PLACEHOLDER]` library-wide until media pass.

---

## Broken internal links

No bogus `LUN-999`-style IDs found. Soft category refs only.

---

## Recommendations (post v1.1 · not blocking Phase V)

1. Backfill وسوم on BRK / WRP / SOP / SNK  
2. Expand SAUCE-011–020 to full template  
3. Differentiate WRP-021 vs WRP-013 editorially  
4. Recalculate BRK–SOP against `dictionary/MASTER.md`
