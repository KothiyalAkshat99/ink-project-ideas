# ranked-neighborhood-walk-catchment rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_missing_refs | s1 | Turn 4 (add): ways at the extract edge point to nodes that are not in the file; keep what is there and say how many references were missing. | s1.missing_refs |
| R_car_profile | s2 | Turn 4 (M): a car comparison like the old QGIS plug-in had: same network without steps, 30 km/h. | s2.car_profile |
| R_barriers | s3 | Turn 4 (add): cycle barriers, kissing gates, stiles and turnstiles on a path put that path out for the wheelchair. | s3.barrier_blocks |
| R_no_single_fix | s5 | Turn 4 (add): when no single fix brings an address back, say so plainly instead of an empty list. | s5.no_single_fix |
| R_no_network | s6 | Turn 4 (add): cells whose centre is more than 200 m from any path are listed as "no network", not counted in or out. | s6.no_network_cells |
| R_combined | s8 | Turn 4 (add): one scenario can carry both edits (site B and the works) at once. | s8.combined |
| R_car_removed | s10 | Turn 2 (remove): the old car profile is dropped with a clear message. | s10.car_removed |
| R_readme | s10 | Turn 6 (wrap): a README for her colleague who will rerun it for the next commune - the wheelchair rules and how to make the worksheet. | s10.readme |

Specs per session: s1 6, s2 6, s3 5, s4 7, s5 6, s6 6, s7 5, s8 6, s9 5, s10 6
