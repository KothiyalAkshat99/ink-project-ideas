# ranked-large-file-removal-simulator rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_chunk_lookup | s1 | Turn 4 (add): look up one chunk by its sha256 and get its references and snapshots. | s1.trio_zero_chunk, s1.trio_render_copy, s1.archive_zero_block |
| R_several_owners | s2 | Turn 4 (M): several owners in one dry run (jlee and jleeuwen together), computed as one selection. | s2.two_owners |
| R_two_subtrees | s3 | Turn 4 (add): several folders in one dry run (2017 and 2018 competitions), computed together. | s3.both_competitions |
| R_unknown_hold | s4 | Turn 3 (B? fallback Q): a hold naming a snapshot the vault does not have is reported, not silently skipped. | s4.unknown_hold |
| R_explain | s4 | Turn 4 (add): explain one chunk - who references it, what the selection drops, which hold or kept file keeps it. | s4.explain_two_holds, s4.explain_reference_copy |
| R_plans_together | s5 | Turn 4 (M): two plan files in one run = the union of both selections, computed together. | s5.both_options |
| R_plan_errors | s5 | Turn 3 (B? fallback Q): a plan line with an unknown keyword stops the run and names the line. | s5.typo_named |
| R_plan_json | s5 | Turn 5 (add): the result as JSON the partners can diff; the same plan gives identical JSON every time. | s5.json_reproducible, s5.json_numbers |
| R_orphan_explain | s6 | Turn 3 (Q then add): explaining an orphan chunk says nothing references it. | s6.explain_orphan |
| R_orphan_packs | s6 | Turn 4 (add): packs that hold only orphan chunks are listed with their bytes. | s6.full_packs |
| R_unaccounted | s7 | Turn 3 (add): chunks only the lost snapshot wrote, that no known manifest uses, are a separate "unaccounted" line. | s7.unaccounted |
| R_refuse_unknown | s7 | Turn 4 (B? fallback Q): a plan that drops the snapshot without a manifest is refused. | s7.refuse_drop_unknown |
| R_moved_copy | s8 | Turn 4 (M): a saved dry run stays valid when the same vault copy sits in another folder. | s8.moved_copy_valid |
| R_memory | s9 | Turn 4 (M): the cut-off table stays under 1 GB of memory (the NAS has 8 GB and the ZFS cache takes most). | s9.curve_memory |
| R_drop_du_figure | s10 | Turn 2 (remove): the file-size ("du") total is gone from every report; partners kept quoting it. | s10.du_figure_gone |
| R_runbook | s10 | Turn 5 (add): RUNBOOK.md for the partners - checking the hashes, re-verifying the dry run before the prune, what the holds mean. | s10.runbook |

Specs per session: s1 7, s2 5, s3 5, s4 7, s5 8, s6 6, s7 5, s8 5, s9 8, s10 6
