# cookhouse rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_textures | s1 | Turn 2: the PNG textures are cooked too, into the same manifest; a texture whose size is not a power of two is refused by name. | s1.manifest, s1.odd_texture |
| R_lod | s2 | Turn 3: auto LOD1 for every mesh (Genevieve's request, notes/auto_lod.md). | s2.lod |
| R_handheld | s2 | Turn 2: everything is cooked for the handheld platform as well, in its own layout. | s2.handheld |
| R_cutoff | s3 | Turn 3: when a recooked file has the same bytes as before (a comment-only edit), nothing that depends on it is recooked. | s3.comment_cutoff |
| R_lint | s4 | Turn 2: a placeholder lint that names the key and the names that differ, and fails the cook. | s4.lint |
| R_preview | s4 | Turn 3: a preview of one key in one locale for a given number, with the right plural form. | s4.fr_zero, s4.en_zero, s4.fr_two |
| R_hook | s6 | Turn 1: a kill hook (environment variable) that stops the cooker in the middle of writing the k-th cache entry. | (none) |
| R_verify_list | s6 | Turn 2: cache verify lists each damaged entry by asset with what is wrong. | s6.verify_torn |
| R_codex | s8 | Turn 2: the codex keys are sorted per locale, with the accent order of each. | s8.codex_ca, s8.codex_fr, s8.codex_en |
| R_explain | s9 | Turn 2: cookhouse cache explain <entry> prints the v2 header. | (none) |

Specs per session: s1 5, s2 4, s3 8, s4 6, s5 7, s6 6, s7 3, s8 5, s9 5, s10 2 (total 51).
