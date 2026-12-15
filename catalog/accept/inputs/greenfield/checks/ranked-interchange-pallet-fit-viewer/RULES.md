# ranked-interchange-pallet-fit-viewer rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_usable_height | s1 | Turn 3: usable load height per pallet type (total height limit minus the deck). | s1.usable_height |
| R_order_totals | s1 | Turn 4: totals per order (cartons, kg, cubic metres). | s1.order_totals, s1.order_m3 |
| R_deterministic | s2 | Turn 3: the same orders give the same plan file, byte for byte. | s2.same_bytes |
| R_pallet_count | s2 | Turn 4: no more pallets than a simple layer-by-SKU build would use. | s2.count |
| R_store_pallet | s3 | Turn 3: each order goes on the pallet type in its PalletType column (two stores take UK pallets). | s3.uk |
| R_load_report | s4 | Turn 3: for each carton the load on top of it against its limit, worst first. | s4.load_report |
| R_side_view | s5 | Turn 3: a side view next to the per-layer top view. | s5.side |
| R_unload_list | s6 | Turn 3: per pallet, the unload order (which drop comes off first). | s6.unload |
| R_check_plan | s7 | Turn 3: check an existing plan file and list the pallets whose centre of gravity is more than 100 mm off. | s7.check_plan |
| R_balance | s7 | Turn 4: the planner keeps new pallets within 100 mm of the centre wherever drop order and crush rules allow. | s7.own_plan |
| R_side_by_side | s8 | Turn 3: per route, both pallet counts side by side with the difference. | s8.per_route |
| R_broken_detail | s9 | Turn 4: for each broken pallet, which cartons and why (overhang or overlap). | s9.detail |
| R_no_height | s9 | Turn 2: next week's R12 is planned with the new master; the SKU without a height is left out and reported, not guessed. | s9.unresolved, s9.rest_planned |
| R_readme | s10 | Turn 7: README for the night-shift lead. | s10.readme |
| R_import | s10 | Turn 2: a loader sheet can be read back in; an untouched one rebuilds the plan exactly and exports to the same sheet. | s10.roundtrip |

Specs per session: s1 8, s2 7, s3 6, s4 6, s5 5, s6 6, s7 7, s8 6, s9 6, s10 6 (total 63).
