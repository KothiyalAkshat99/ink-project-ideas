# fwpack rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_hex_addressing | s1 | extended segment (type 02) and linear (type 04) addressing both work | s1.type02_bootloader |
| R_hard_errors | s1 | bad input stops with a hard error naming the line or address, never silent output | s1.bad_checksum_line, s1.overlap_diff_error |
| R_cmp | s1 | Turn 4: cmp exits 0 for same data, 1 for different, 2 for input errors | s1.cmp_same_crlf, s1.cmp_different |
| R_bin | s1 | Turn 5: a raw .bin from the lowest used address with the fill byte in the gaps, for the old ISP programmer | s1.bin_export |
| R_verify | s2 | Turn 5: verify exits 0 for a good image and 1 naming the failing part | s2.verify_ok, s2.verify_app_flip, s2.verify_header_flip |
| R_crc_list | s2 | Turn 3: crc --list prints every named CRC model with its parameters and its check value on 123456789 | s2.crc_list |
| R_regions | s3 | blobs go where regions.cfg says, gaps outside regions are never filled, overlaps are errors | s3.qspi_blobs, s3.regions_fi_overlap, s3.merge_memory |
| R_export | s3 | Turn 6: one named region written as a raw .bin from the region base to the last used byte, gaps 0xFF | s3.export_qspi |
| R_map_parse | s4 | GNU maps parse the same with wrapped names, Windows paths and CRLF | s4.ble_23, s4.linepc_same, s4.crypto_24_csv |
| R_reserved_ram | s4 | Turn 4: the stack/heap reservation is its own RAM line in the size report | s4.heap_stack_line |
| R_budget_exact | s5 | Turn 4: exactly at a budget passes; a warn level at 90 % is inclusive and does not fail CI | s5.budget_at_limit, s5.warn_90 |
| R_budget_unknown | s5 | Turn 3: a budget naming a module that does not exist warns | s5.ble_renamed_warns |
| R_bin_base | s6 | Turn 6: raw binaries need an explicit base address | s6.bin_base, s6.bin_needs_base |
| R_offset | s6 | Turn 3: --offset moves an image to another address; the result must stay inside 32 bits. | s6.offset_qspi |
| R_titxt | s6 | Turn 4: TI-TXT files are read and written too. | s6.titxt |
| R_patch_format | s7 | Turn 5: apply --check exits 0 ok, 1 wrong base, 2 corrupt/unknown patch | s7.check_reference_patch, s7.check_wrong_base, s7.check_corrupt |
| R_patch_info | s7 | Turn 5: patch-info prints what is in a patch: base and target CRC, sizes, copied vs new bytes | s7.patch_info_crcs |
| R_unattributed | s8 | Turn 7: bytes no prefix matches go to an unattributed bucket | s8.lto_unattributed |
| R_longest_prefix | s8 | the longest matching symbol prefix wins | s8.longest_prefix |
| R_top_symbols | s8 | Turn 4: the biggest symbols are listed with their size (--top 20). | s8.top_symbol |
| R_precedence | s9 | Turn 7: --set key=value for one-off builds; command line > variant > base | s9.set_version |
| R_removed_flags | s9 | Turn 5: the flags nobody needs any more (--legacy-crc, --fill-gaps-all) are gone; using one gives a message that points to the config key. | s9.removed_flag_hint |
| R_speed | s10 | delta on 8 MB stays fast and small in memory | s10.delta_8mb, s10.delta_8mb_rss |
| R_check_variant | s10 | Turn 7: check variant.toml validates a variant before building (inputs exist, blobs fit their regions, header slot free), names what is wrong and exits 1 | s10.check_missing_blob, s10.check_oversize |
