# ranked-accessible-kerb-survey rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_no_geometry | s1 | Turn 3 (B/Q): a feature saved without a GPS fix (null geometry) is skipped and listed with the reason, never placed at 0,0. | s1.no_geometry |
| R_unknown_usrn | s1 | Turn 4 (add): a USRN that is not in streets.csv shows as an unknown street with the USRN, the crossing is still listed. | s1.unknown_usrn |
| R_gradient_ratio | s2 | Turn 4 (add): gradients typed as 1:N on the old form become percent (1:12 = 8.33 %). | s2.gradient_ratio |
| R_blank_confidence | s3 | Turn 3 (add): a blank confidence on the v2 form counts as approximate (nobody said it was gauged). | s3.blank_confidence |
| R_side_inferred | s4 | Turn 4 (add): a blank side letter takes the other letter when the crossing's other approach is labelled. | s4.side_inferred |
| R_empty_geometry | s5 | Turn 4 (B/Q): a GeoPackage row with an empty point is skipped and reported like a null GeoJSON geometry. | s5.empty_geometry |
| R_dup_count | s6 | Turn 3 (add): the import says how many exact duplicates it dropped. | s6.dup_count |
| R_history | s6 | Turn 4 (B/Q): an edited record keeps its earlier version as history. | s6.history |
| R_one_to_one | s7 | Turn 3 (B/Q): one of last year's crossings can match only one crossing this year; if two claim it, both go to review. | s7.one_to_one |
| R_not_revisited | s7 | Turn 4 (add): last year's crossings nobody matched are listed as not revisited. | s7.not_revisited |
| R_edge_box | s8 | Turn 4 (B/Q): a box that runs past the photo's edge is clipped, not refused. | s8.edge_box |
| R_verify | s9 | Turn 4 (add): crossings whose deciding upstand is approximate are marked "verify on site". | s9.verify |
| R_tracker_removed | s10 | Turn 2 (remove): the old Excel tracker CSV export is dropped with a clear message. | s10.tracker_removed |

Specs per session: s1 6, s2 7, s3 6, s4 6, s5 6, s6 7, s7 6, s8 7, s9 8, s10 6
