# ranked-orbit-greenhouse-builder rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_ring_order | s1 | Turn 3: print the sockets in ring order (by angle), not file order. | s1.order |
| R_json | s1 | Turn 5: the same listing as JSON (--json). | s1.json |
| R_hatch_refused | s2 | Turn 2: placing a crop in the hatch is refused with a reason. | s2.hatch |
| R_cost | s2 | Turn 3: total build cost of the placed crops. | s2.cost |
| R_per_tick | s3 | Turn 3: a per-tick trace for one socket (tick, sun angle, lit or why not). | s3.trace |
| R_sheet_diff | s3 | Turn 4: compare with Kasia's sheet and list the sockets that differ by more than 0.01 h. | s3.sheet_diff |
| R_totals | s4 | Turn 3: supply, delivered and unmet totals so supply and demand reconcile. | s4.totals |
| R_bottleneck | s4 | Turn 4: name the pipes that are full (the bottleneck). | s4.bottleneck |
| R_screenshot_hues | s5 | Turn 3: crops drawn in their own colours in the ring picture. | s5.hues |
| R_hatch_drag | s5 | Turn 4: dragging onto the hatch is refused and leaves the layout unchanged. | s5.hatch_drag |
| R_render | s5 | Turn 3: `render` draws the ring of a layout to a PNG with tiny-skia. | s5.picture |
| R_by_crop | s6 | Turn 3: the loss grouped by crop as well as by socket. | s6.loss |
| R_breakdown | s7 | Turn 3: show yield and margin parts of each score, not only the total. | s7.yields |
| R_orbit_summary | s8 | Turn 3: print the orbit's period and tick in minutes so she can see both schedules use the same units. | s8.summary |
| R_cases | s9 | Turn 3: run the producer's review cases (named scenarios) and say pass or fail for each. | s9.cases_fail, s9.cases_pass |
| R_worst | s9 | Turn 5: the disruption item that fails the layout most often. | — |
| R_fast | s9 | Turn 4: the 500 scenarios finish within seconds, with the same result for the same seed. | s9.fast |
| R_readme | s10 | Turn 3: notes (README) for the other designer. | s10.readme |

Specs per session: s1 7, s2 7, s3 8, s4 8, s5 8, s6 6, s7 7, s8 7, s9 7, s10 7 (total 72).
