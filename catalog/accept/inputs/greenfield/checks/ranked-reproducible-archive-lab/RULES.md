# archdiff rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_owner | s3 | Turn 3: owners become root:root except var/lib/gateway and everything in it; both builds then give one archive. | s3.normalised_listing, s3.pack_7781_norm, s3.builds_converge |
| R_odd_report | s4 | Turn 2: a check that lists odd modes without packing, quiet on a clean build. | s4.clean_build_quiet |
| R_scripts | s4 | Turn 4: a file starting with #! but without an x bit is odd too. | s4.odd_modes, s4.hidden_setgid |
| R_container | s5 | Turn 3: a separate section for the wrapping: entry order, gzip time and gzip file name. | s5.container |
| R_gzip_os | s6 | Turn 3: the operating system byte in the gzip header is reported as its own difference. | s6.hidden_os_byte |
| R_swu_pack | s7 | Turn 3: pack a staging folder into a .swu, sw-description as the first member, same bytes every time. | s7.swu_pack_order, s7.swu_twice |
| R_zip_pack | s8 | Turn 3: pack a tree to zip with Unix modes and Info-ZIP symlinks, same bytes every time. | s8.zip_pack, s8.zip_twice |
| R_recipe | s9 | Turn 3: archdiff writes a recipe with each pack and can rebuild from it. | s9.recipe_rebuild |
| R_no_sort | s10 | Turn 2: remove --no-sort (added in s2 turn 4). | s10.no_sort_removed |

Specs per session: s1 3, s2 5, s3 5, s4 5, s5 3, s6 6, s7 5, s8 4, s9 5, s10 4
