# lottrace rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unresolved | s1 | Turn 3: references the import cannot resolve (an oil silo instead of a lot) are listed, not dropped silently. | s1.unresolved |
| R_supplier_lot | s1 | Turn 4: a trace can start from the supplier's lot code as printed on the bag, not only from the receipt lot. | s1.supplier_lot |
| R_backward | s1 | Turn 2: a trace can start from a pallet label and go backward to the batch and its ingredient lots with kilograms. | s1.backward |
| R_silo | s2 | Turn 4: oil comes from SILO-OIL-1, filled by tankers and cleaned weekly; a batch used every tanker in the silo since the last clean. | s2.silo_merge |
| R_inferred | s2 | Turn 5: a batch with a recipe ingredient but no consumption row gets inferred links to that ingredient's lots received in the 3 days before, marked inferred. | s2.inferred |
| R_backward_rework | s2 | Turn 6: backward traces follow rework back into the batches that fed the tote. | s2.backward_rework |
| R_relabel_backward | s3 | Turn 2: a backward trace starts from either label of a relabelled pallet. | s3.backward_new_label |
| R_case_notes | s4 | Turn 4: case notes and a status per affected customer (to notify, notified, acknowledged). | s4.customer_status |
| R_hold | s4 | Turn 2: the hold list is the affected pallets and lots still on site in the WMS stock snapshot, with their locations. | s4.hold, s4.hold_only_on_site |
| R_closeout | s5 | Turn 3: the close-out report shows time to scope, time to notify and time to the last acknowledgement. | s5.closeout |
| R_units | s6 | Turn 2: quantities in a trace are shown in kg for ingredients and cases for finished goods, whatever unit each plant posted. | s6.kg_total, s6.p2_backward_kg |
| R_gaps | s7 | Turn 2: batches with neither a consumption row nor a line scan for a recipe ingredient are listed as data gaps to resolve by hand. | s7.gaps |
| R_timing | s8 | Turn 2: a trace can print how long it took (a timing line in milliseconds). | s8.trace_fast |
| R_match_kind | s9 | Turn 3: the match report says how each code matched (exact, leading zeros, prefix, suffix, case). | s9.match_kind |
| R_unmatched | s9 | Turn 3: the match report also lists the codes neither plant ever received. | s9.unmatched |
| R_pack_repro | s10 | Turn 4: freezing the same case twice gives byte-identical packs. | s10.pack_repro |
| R_rerun | s10 | Turn 2: re-running a closed case on today's data lists what arrived after it was closed. | s10.rerun_shows_late |

Specs per session: s1 8, s2 7, s3 4, s4 5, s5 4, s6 4, s7 4, s8 4, s9 4, s10 4 (total 48).
