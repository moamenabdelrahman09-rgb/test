# Publishing pipeline — Project Atlas

Incremental stages:

1. **Compose** (`compose.py`) — Markdown → component HTML → `book/export/handbook-composed.html`
2. **Design-system verify** — `styles/phase2-reader.css` + reader scrub · report: `book/export/PHASE2_VISUAL_REPORT.md` ✅
3. **Paged.js sample** — `book/export/SAMPLE_PUBLICATION.pdf` ✅ (await approval)
4. Full book PDF (Phase 4) — blocked until sample approved

Never use raw `markdown.convert()` + Chrome print for the final publication.
