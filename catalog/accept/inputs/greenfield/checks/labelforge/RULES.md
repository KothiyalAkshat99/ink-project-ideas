# labelforge rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_upca_ean8 | s1 | Turn 5: EAN-8 and UPC-A for the small packs and the US importer. | s1.ean8, s1.upca |
| R_utf8_export | s1 | Turn 4 (add): a UTF-8 export of the old tool file. | s1.utf8_export |
| R_check_report | s1 | Turn 4: a check over the whole product file lists every bad code with its line and the right check digit; non-zero exit when any row is refused. | s1.check_report |
| R_best_before | s2 | Turn 4: the best-before date comes from the production date plus the product's shelf days. | s2.best_before_dates |
| R_code39 | s2 | Turn 3: the same lot as Code 39 with its check character for the old cold-store scanner. | s2.code39 |
| R_start_at | s3 | Turn 2: start at sticker 5 of a partly used sheet. | s3.start_at_5 |
| R_forced_version | s4 | Turn 4: a forced version that is too small is refused, naming the smallest. | s4.forced_version_refused |
| R_info | s4 | Turn 4: an info line with version, mode, mask and printed size. | s4.qr_info |
| R_ecc_level | s4 | Turn 6: the error-correction level is set per template or option, up to the highest. | s4.qr_ecc_h_version |
| R_preview | s5 | Turn 3: a preview picture of the label at the printer's own dots. | s5.png_preview |
| R_300dpi | s5 | Turn 5: a profile for the 300-dpi Zebra too. | s5.zebra_300 |
| R_check_scans | s6 | Turn 3: check lists the AIs of a scanner read, bracketed or raw, or says what is wrong. | s6.check_scans |
| R_itf14 | s6 | Turn 5: ITF-14 on plain shipper cartons. | s6.itf14 |
| R_lock | s7 | Turn 5 (reliability): a second process waits on the counter file; serials never reused. | s7.serials_disjoint |
| R_price_ean | s7 | Turn 7: price-embedded EAN for the deli counter: 22, the 5-digit article, the price in cents in 5 digits, then the check digit. | s7.price_eans |
| R_content_symbol | s7 | Turn 7: the pallet label gets a second GS1-128 symbol for its contents: case GTIN, number of cases, lot. | s7.content_symbol |
| R_forced_size | s8 | Turn 4: a forced symbol size, refused if too small. | s8.forced_size_refused |
| R_dry_run | s9 | Turn 3: a dry run shows what a run would print without using numbers. | s9.dry_run_reserves_nothing |
| R_svg_removed | s9 | Turn 4: SVG output is dropped, with a message. | s9.svg_removed |
| R_staff_menu | s10 | Turn 7 (outside): the staff menu prints the day's CSV; a double Enter on print prints once. | s10.menu_prints_same_zpl, s10.menu_double_enter_once, s10.menu_bad_csv_line |
| R_audit | s10 | Turn 5: labelforge audit FILE.zpl measures quiet zones (in X) and module dots per symbol and exits non-zero when something is below the spec. | s10.audit_flags_quiet_zone |

Specs per session: s1 8, s2 5, s3 5, s4 5, s5 5, s6 4, s7 4, s8 4, s9 4, s10 7
