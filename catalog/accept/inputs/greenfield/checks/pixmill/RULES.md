# pixmill rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_decode_exact | s1 | PNG and TIFF decode is pixel-exact (palette expanded, all filters, Adam7, strips, II/MM, PackBits) | s1.palette_trns_exact, s1.tiff_mm_packbits_exact |
| R_fit | s1 | fit-inside sizes: scale=min(box/w,box/h,1), round half up, never upscale | s1.fit_inside_800, s1.no_upscale |
| R_prove | s1 | Turn 3: stats (mean/min/max per channel as CSV) and diff A B (max difference, RMSE, PSNR), to prove a copy is the same picture | s1.diff_numbers, s1.stats_mean |
| R_jpeg | s2 | baseline JPEG decode within reference tolerance for all subsamplings, sizes and restart intervals | s2.decode_420, s2.decode_odd_size, s2.decode_restart, s2.decode_grey |
| R_problems | s2 | broken or unsupported files are listed with a reason | s2.truncated_warned, s2.twelve_bit_refused |
| R_orient | s3 | all eight EXIF orientations come out upright | s3.orientation_6_upright, s3.orientation_5_transpose, s3.orientation_7_transverse, s3.jpeg_sideways_dims |
| R_encode | s3 | JPEG encode quality and size | s3.q85_psnr, s3.thumb_budget |
| R_linear | s4 | resampling in linear light with the named filters | s4.gamma_checkerboard, s4.lanczos_photo, s4.box_photo |
| R_alpha | s4 | alpha images resampled premultiplied, no dark fringe | s4.logo_alpha_no_fringe |
| R_16bit | s5 | 16-bit data carried exactly and reduced to 8 bit without banding | s5.tiff16_exact, s5.sky_no_banding |
| R_colour | s5 | AdobeRGB→sRGB by the embedded matrix/TRC profile, clipping stated | s5.patch_neutral, s5.patch_green_clipped |
| R_progressive | s6 | progressive JPEG decode within reference tolerance | s6.progressive, s6.progressive_2 |
| R_refusals | s6 | Turn 4: unreadable files refused with reasons; CMYK converted | s6.sof9_refused, s6.empty_refused, s6.cmyk_converted |
| R_dupes | s6 | Turn 7: exact and near duplicates grouped by picture content | s6.exact_duplicates |
| R_stream | s7 | huge masters stream in bounded memory | s7.newspaper_rss, s7.newspaper_time |
| R_ledger | s7 | Turn 5: the whole folder runs on all cores; the SQLite job ledger counts done/failed/pending, keeps the reason of a failure and resumes | s7.bulk_counts |
| R_status | s7 | Turn 8: pixmill status shows done / failed / left from a second terminal, and nothing is left after a full run | s7.status_after |
| R_dzi | s8 | Deep Zoom geometry: level count, level sizes, tile counts, overlap 1 | s8.dzi_xml, s8.levels_tiles |
| R_orient_tiles | s8 | tiles in displayed geometry for rotated masters | s8.orient6_geometry |
| R_catalogue | s8 | Turn 5: static catalogue folder: item index, item files, pages; items by offset and limit | s8.items_index, s8.item_file, s8.paging, s8.negative_offset |
| R_safety | s8 | Turn 9: ids with .. or / never read or write outside the output folder | s8.traversal_refused |
| R_preview | s8 | Turn 2: a command stitches the tiles of one level (or a region of it) back into a PNG, at the size of that level and upright | s8.preview_full, s8.preview_level_size |
| R_tile_changes | s8 | Turn 11: a tile change list that is identical on a rebuild of unchanged masters, so only changed tiles are copied | s8.sha_list_stable |
| R_crop | s9 | border detection and deskew within tolerance | s9.crop_size_001, s9.crop_size_002, s9.skew_report |
| R_decoys | s9 | full-bleed photos and dark negatives are not cropped into | s9.decoy_full_bleed |
| R_yaml | s10 | Turn 2: a recipe check that makes nothing; YAML recipes with line:column errors; BOM/CRLF accepted | s10.yaml_error_position, s10.notepad_bom_crlf |
| R_old | s10 | Turn 2: old-format recipes run, and pass the recipe check, with a deprecation warning | s10.old_recipe_warned |
| R_paths | s10 | Turn 5: Unicode/NFD and spaced paths work | s10.unicode_folder |
