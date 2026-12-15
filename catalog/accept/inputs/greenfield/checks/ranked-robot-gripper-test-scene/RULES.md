# gripbench (ranked-robot-gripper-test-scene) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pad_override | s4 | Turn 4: a pad override (silicone vs aluminium) on the command line. | s4.mug_aluminium_slips, s4.coffee_aluminium |
| R_replay_all | s6 | Turn 4: the whole log is replayed in one run as a table, and the same log always gives the same output. | s6.deterministic |
| R_scene_error | s9 | Turn 3: a bad scene file raises SceneError with the line number, a misspelt key included. | s9.bad_scene |

Specs per session: s1 3, s2 3, s3 4, s4 4, s5 5, s6 4, s7 2, s8 5, s9 4, s10 3
