# pciplan rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_interfreq | s1 | Turn 2-4: relations between cells on different carriers (or technologies) never make a PCI conflict. | s1.interfreq_not_conflict |
| R_weights | s1 | Turn 4: the score weights are collision 100, confusion 50, mod-3 5, mod-30 1 per pair. | s1.score |
| R_mod | s1 | Turn 3: the report also lists mod-3 and mod-30 clashes per neighbour pair, with a total per type. | s1.conflicts, s1.totals |
| R_border | s2 | Turn 2 (M): new cells never get a PCI on the venue's macro border list; ranges come from venues.csv. | s2.range_and_border |
| R_vn_check | s2 | Turn 3: the check counts same-carrier cells within 150 m on any floor as neighbours when asked, with the totals. | s2.virtual_conflicts |
| R_altara_split | s3 | Turn 2: change orders per vendor. Altara cells take the PCI as physicalLayerCellIdGroup and physicalLayerSubCellId (two commands); Brevik cells are blocked, modified, unblocked. | s3.change_orders |
| R_ssb | s4 | Turn 2: NR cells conflict only with NR cells on the same SSB frequency; mod-30 is LTE only. | s4.cross_ssb |
| R_ho_threshold | s5 | Turn 2: a cell pair counts as measured neighbours when its handover attempts in the file total 100 or more (either direction). | s5.noise_ignored |
| R_locked | s6 | Turn 2: locked cells are never retuned, even when that leaves a conflict. | s6.locked |
| R_seed | s6 | Turn 3 (M): the same seed gives the same change list. | s6.deterministic |
| R_border_cells | s7 | Turn 3: the check against a new border list flags only cells marked border=yes in the inventory. | s7.border_change |
| R_removed | s7 | Turn 4: the conflicts and totals with a cell removed. | s7.removed_cell |
| R_vn_request | s9 | Turn 3 (M): asking for virtual neighbours gets a warning that they were removed (measured relations replace them); the report is computed without them. | s9.old_option |
| R_names | s10 | Turn 2-4: MNO-C's fixed-width file names venues by upper-case name cut at 24 characters; match them to the venue list. | s10.mno_c_only |
