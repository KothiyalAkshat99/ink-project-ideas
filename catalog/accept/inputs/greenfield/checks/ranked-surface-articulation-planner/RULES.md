#  rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_perimeter | s1 | Turn 3: the boundary length of every panel, to compare with the tape-measure numbers on the job sheet. | s1.perimeter |
| R_three_panels | s1 | Turn 4: the little three-flap test file loads too (triangles only, no normals, no materials). | s1.three_panels |
| R_compare_old | s2 | Turn 4: compare the new SIDE_P pattern with the 2019 hand pattern (perimeter and area differences). | s2.compare_old |
| R_defect | s2 | Turn 5: say how far from developable a refused panel is (largest angle defect in degrees). | s2.defect |
| R_split_top | s3 | Turn 4: the version with the TOP split down the middle (a seam meeting three panels at its ends). | s3.split_top_seam |
| R_seam_csv | s3 | Turn 5: the seam table saved as a CSV file next to the patterns. | s3.seam_csv |
| R_mean_strain | s4 | Turn 3: the mean strain as well as the worst, so he can compare with the plug-in. | s4.mean_strain |
| R_strain | s4 | Turn 3: report the worst edge strain in percent and write a strain map SVG. | s4.strain_max, s4.svg |
| R_mismatch | s4 | Turn 5: the seam table shows how far the domed TOP edges now differ from the sides they sew to. | s4.mismatch_side, s4.mismatch_back |
| R_label | s5 | Turn 4: the panel name and job number written on the pattern (TEXT on the PEN layer) so the cutter operator can label pieces. | s5.label |
| R_hem | s5 | Turn 3: free edges get the 40 mm hem from the table, not the seam allowance. | s5.side_cut_area, s5.top_cut_area, s5.back_cut_area |
| R_notches | s5 | Turn 5: notches on layer NOTCH every 300 mm along each seam, on both panels so they line up. | s5.side_notches, s5.top_notches |
| R_lines | s6 | Turn 3: say which faces are wrong by their line in the OBJ file, so the apprentice can find them in a text editor. | s6.flip_lines, s6.badindex_line |
| R_fix_flips | s6 | Turn 5: an option to turn the flipped faces round and carry on (only flips; holes and the rest still stop). | s6.fix_flips, s6.fix_flips_not_holes |
| R_threshold | s7 | Turn 4: the 3 mm threshold as an option (the bimini maker wants 1 mm on clear PVC). | s7.threshold_1mm |
| R_seam_length | s8 | Turn 3: total seam length per layout, because welding time is paid by the metre. | s8.seam_length |
| R_threads | s9 | Turn 4: use the other cores of the cutter PC (panels are independent). | s9.threads_same |
| R_identical | s10 | Turn 4: the same input gives byte-identical files on every run. | s10.deterministic |

Specs per session: s1 9, s2 8, s3 7, s4 8, s5 7, s6 11, s7 7, s8 6, s9 7, s10 7 (total 77).
