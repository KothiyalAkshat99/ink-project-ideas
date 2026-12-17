# dotwise rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pages | s1 | Turn 3: `dotwise emboss FILE --out F.brf` writes pages with numbers and headings as docs/PAGES.md says, --cells and --lines for other machines. | s1.letter_pages, s1.headings, s1.narrow |
| R_dots | s1 | Turn 5: `--dots` prints Unicode braille patterns instead of braille ASCII, for the display. | s1.dots |
| R_old | s2 | Turn 3: `read --code old` reads the house code of his school (docs/OLDCODE.md): no capitals, joined to/into/by, page number on top, 32 cells. | s2.old_nights, s2.old_recipes |
| R_small | s3 | Turn 3: contracted pages for the embosser too: emboss takes --contracted with everything of docs/PAGES.md. | s3.short_pages |
| R_see | s4 | Turn 3: `[[see Title]]` becomes "page" and the number of the page where that heading stands, also when the number itself moves the text. | s4.see_rules, s4.see_big, s4.see_big_short |
| R_library | s9 | Turn 2: `dotwise library OLD --out NEW --report FILE` moves the shelf over as docs/LIBRARY.md says. | s9.report, s9.shelf_report, s9.moved_recipes_txt, s9.moved_recipes_brf, s9.moved_nights_txt, s9.moved_letter_2019_brf |
