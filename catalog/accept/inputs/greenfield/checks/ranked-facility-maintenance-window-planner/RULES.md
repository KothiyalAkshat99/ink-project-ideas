# ranked-facility-maintenance-window-planner rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_case | s1 | Turn 2 (B?): the export writes some isolation ids in lower case; the register spelling is the real one. | s1.isolation_jobs |
| R_status | s1 | Turn 3 (B?): CANC and COMP rows are not planned (PLANNING_RULES.md). | s1.area_hours |
| R_cycle | s2 | Turn 3 (B?): a loop in the predecessors is named, not looped on or silently dropped. | s2.cycle |
| R_done_pred | s2 | Turn 1: a predecessor that is COMP counts as done; a job may start when all predecessors finish. | s2.earliest |
| R_handover | s3 | Turn 1: nothing in an area starts before the area is handed to maintenance. | s3.earliest_rundown |
| R_shade | s4 | Turn 1: an isolation is shaded from the first start to the last finish of the jobs that list it (PLANNING_RULES.md). | s4.isolations |
| R_order | s5 | Turn 2 (M): lowest WO number first among jobs whose predecessors are planned (PLANNING_RULES.md). | s5.plan |
| R_shift | s5 | Turn 1: a job must fit inside one shift of a crew with its craft; lower crew id on ties. | s5.ndt_reason |
| R_unres | s5 | Turn 3 (B?): jobs nobody can do are listed with a reason, not dropped. | s5.unresolved |
| R_buffers | s6 | Turn 1: cooldown after hand-over for entry jobs; cure after the job before its successors (buffers.csv). | s6.plan |
| R_hold | s7 | Turn 1: steam hold = first start to last finish of ISO-STM-01 jobs, in minutes (plan_options_note.txt). | s7.compare |
| R_lock | s8 | Turn 1: a locked job keeps its start and crew; everything else is planned around it. | s8.plan |
| R_conflict | s9 | Turn 3 (B?): a job pushed out of its crew's last shift is a conflict, not quietly moved to another crew. | s9.conflicts |
| R_push | s9 | Turn 1: jobs keep their crew and move only as far as they must; started and locked jobs do not move. | s9.affected |
| R_mspdi | s10 | Turn 1: MS Project XML with one task per planned WO (WO number in the name), start and finish as planned. | s10.export |

Specs per session: s1 3, s2 3, s3 2, s4 3, s5 3, s6 3, s7 2, s8 3, s9 3, s10 3
