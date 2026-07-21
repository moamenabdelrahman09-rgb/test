# Step 2 — Full digital handbook (approved sample style)

**Status:** Generated  
**Design:** Same system as approved Step 1 sample (`digital-handbook.css`)  
**Content:** Unchanged (recipes / nutrition / meal plans frozen)

## Open these

1. **`handbook-composed.html`** — full book on screen (preferred)
2. **`handbook-digital.pdf`** — full digital PDF  
3. Arabic-named copy: **`دليل-خسارة-الدهون-الذكي-رقمي.pdf`**

Sample still available: `sample-publication.html` · `SAMPLE_PUBLICATION.pdf`

## Counts

- 365 recipe cards · 56 meal days · chapters + front/back matter

## Presentation fixes included

- Arabic display cleanup (Persian letters → Arabic-friendly forms; leftover English tokens)
- “1 حصص” → “حصة واحدة”
- Ingredient tables read 4-column dictionary format correctly
- Meal days: Breakfast → Lunch → Dinner → Snacks (approved sample style)
- Denser chapters · compact multi-recipe grids · no images
- Technical IDs / English tag pills hidden from the reader face

## Regenerate

```text
cd publish
python compose.py
python print_handbook.py
```
