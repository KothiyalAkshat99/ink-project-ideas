# fwpack rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_hex_addressing | s1 | extended segment (type 02) and linear (type 04) addressing both work | s1.type02_bootloader |
| R_hard_errors | s1 | bad input stops with a hard error naming the line or address, never silent output | s1.bad_checksum_line, s1.overlap_diff_error |
| R_cmp | s1 | cmp exits 0 for same data, 1 for different, 2 for input errors | s1.cmp_same_crlf, s1.cmp_different |
| R_verify | s2 | verify exits 0 for a good image and 1 naming the failing part | s2.verify_ok, s2.verify_app_flip, s2.verify_header_flip |
| R_regions | s3 | blobs go where regions.cfg says, gaps outside regions are never filled, overlaps are errors | s3.qspi_blobs, s3.regions_fi_overlap, s3.merge_memory |
| R_map_parse | s4 | GNU maps parse the same with wrapped names, Windows paths and CRLF | s4.ble_23, s4.linepc_same, s4.crypto_24_csv |
| R_budget_exact | s5 | exactly at a budget passes; the warn level is inclusive | s5.budget_at_limit, s5.warn_90 |
| R_budget_unknown | s5 | a budget naming a module that does not exist warns | s5.ble_renamed_warns |
| R_bin_base | s6 | raw binaries need an explicit base address | s6.bin_base, s6.bin_needs_base |
| R_patch_format | s7 | apply --check exits 0 ok, 1 wrong base, 2 corrupt/unknown patch | s7.check_reference_patch, s7.check_wrong_base, s7.check_corrupt |
| R_unattributed | s8 | bytes no prefix matches go to an unattributed bucket | s8.lto_unattributed |
| R_longest_prefix | s8 | the longest matching symbol prefix wins | s8.longest_prefix |
| R_precedence | s9 | command line > variant > base | s9.set_version |
| R_speed | s10 | delta on 8 MB stays fast and small in memory | s10.delta_8mb, s10.delta_8mb_rss |
