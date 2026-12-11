# labelforge rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_upca_ean8 | s1 | Turn 5: EAN-8 and UPC-A for the small packs and the US importer. | s1.ean8, s1.upca |
| R_utf8_export | s1 | Turn 4 (support): a UTF-8 export of the old tool file. | s1.utf8_export |
| R_best_before | s2 | Turn 1: best-before date from production date + shelf days. | s2.best_before_dates |
| R_code39 | s2 | Turn 4 (add+M): Code 39 for the cold-store scanner. | s2.code39 |
| R_start_at | s3 | Turn 4/5: start at label 5 on a partly used sheet. | s3.start_at_5 |
| R_forced_version | s4 | Turn 6 (add+T): a forced version that is too small is refused, naming the smallest. | s4.forced_version_refused |
| R_300dpi | s5 | Turn 1: a 300-dpi profile too. | s5.printer_300 |
| R_itf14 | s6 | Turn 1: ITF-14 on plain shipper cartons. | s6.itf14 |
| R_lock | s7 | Turn 4 (reliability): a second process waits on the counter file; serials never reused. | s7.serials_disjoint |
| R_forced_size | s8 | Turn 4 (M): a forced symbol size, refused if too small. | s8.forced_size_refused |
| R_svg_removed | s9 | Turn 5 (remove): SVG output dropped. | s9.svg_removed |
| R_staff_menu | s10 | Turn 6 (outside): the staff menu prints the day's CSV; a double Enter on print prints once. | s10.menu_prints_same_zpl, s10.menu_double_enter_once, s10.menu_bad_csv_line |

Specs per session: s1 8, s2 5, s3 5, s4 5, s5 5, s6 4, s7 4, s8 4, s9 4, s10 7
