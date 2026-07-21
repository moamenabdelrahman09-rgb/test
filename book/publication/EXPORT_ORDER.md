# Publication export order

Use this sequence when assembling the interactive PDF (Phase Export — after PUBLICATION_READY_REPORT = PASS).

1. `00-front-matter/01-cover`
2. `00-front-matter/02-copyright`
3. `00-front-matter/03-toc`  ← TOC page
4. `00-front-matter/04-welcome`
5. `00-front-matter/05-how-to-use`
6. `publication/part-dividers/part-01-foundations.md`
7. All `part-01-foundations/*/chapter.md` (06→11)
8. `publication/part-dividers/part-02-food-guide.md`
9. All `part-02-food-guide/*/chapter.md` (12→21)
10. `publication/part-dividers/part-03-shopping-prep.md`
11. All `part-03-shopping-prep/*/chapter.md` (22→27)
12. `publication/part-dividers/part-04-recipes.md`
13. `part-04-recipes/00-library-overview.md` + each category `architecture.md` then recipes by index category order
14. `publication/part-dividers/part-05-program.md`
15. `part-05-8-week-program` weeks 01→08 (README → days → shopping → meal-prep → progress → notes)
16. `publication/part-dividers/part-06-eating-outside.md`
17. Part VI content when authored
18. `publication/part-dividers/part-07-success.md`
19. Part VII content when authored
20. Appendices (MANIFEST back matter → export files):
    - `bm-glossary` → `99-back-matter/glossary/chapter.md`
    - `bm-references` → `99-back-matter/references/chapter.md`
    - `bm-index` → `recipe-index.md` (print/export **by category chunks**; pointer chapter: `99-back-matter/index/chapter.md`)

Stylesheet: `styles/book.css` (imports tokens · components · publication).
