# pciplan rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_interfreq | s1 | Turn 2-4: relations between cells on different carriers (or technologies) never make a PCI conflict. | s1.interfreq_not_conflict |
| R_weights | s1 | Turn 3-5: the score weights are collision 100, confusion 50, mod-3 5, mod-30 1 per pair. | s1.score |
| R_border | s2 | Turn 2-4: new cells never get a PCI on the venue's macro border list; ranges come from venues.csv. | s2.range_and_border |
| R_altara_split | s3 | Turn 2-4: Altara cells take the PCI as physicalLayerCellIdGroup and physicalLayerSubCellId (two commands); Brevik cells are blocked, modified, unblocked. | s3.change_orders |
| R_ssb | s4 | Turn 2-4: NR cells conflict only with NR cells on the same SSB frequency; mod-30 is LTE only. | s4.cross_ssb |
| R_ho_threshold | s5 | Turn 2-4: a cell pair counts as measured neighbours when its handover attempts in the file total 100 or more (either direction). | s5.noise_ignored |
| R_locked | s6 | Turn 2-4: locked cells are never retuned, even when that leaves a conflict. | s6.locked |
| R_border_cells | s7 | Turn 2-4: the border check flags only cells marked border=yes in the inventory. | s7.border_change |
| R_vn_request | s9 | Turn 2-4: asking for virtual neighbours gets a warning that they were removed (measured relations replace them); the report is computed without them. | s9.old_option |
| R_names | s10 | Turn 2-4: MNO-C's fixed-width file names venues by upper-case name cut at 24 characters; match them to the venue list. | s10.mno_c_only |
