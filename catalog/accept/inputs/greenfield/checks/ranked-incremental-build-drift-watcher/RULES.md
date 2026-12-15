# ranked-incremental-build-drift-watcher rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dir_input | s1 | Turn 4 (add): the same pairing works on an unpacked build directory, not only on a .tar.gz. | s1.dir_input |
| R_damaged_archive | s2 | Turn 4 (B?): an archive that is cut short (upload interrupted) is reported as damaged, not a crash. | s2.damaged_archive |
| R_buildid | s2 | Turn 3 (add): in an ELF executable the build-id note's descriptor is ignored too (-Wl,--build-id=uuid gives a new id per link); nothing else. | s2.buildid_noise_masked |
| R_ran_this_build | s3 | Turn 3 (add): list the steps the warm build actually ran this time (log mtime after started_at). | s3.ran_in_warm |
| R_why_target | s3 | Turn 4 (M): explain one target: which of its inputs differ. | s3.why_modbus |
| R_slowest | s4 | Turn 4: the five slowest steps of each build with their durations. | s4.slowest |
| R_locate_cmd | s4 | Turn 5: locate says "command changed" when a first divergent target's command hash differs. | s4.locate_reason |
| R_unused_allow | s5 | Turn 4 (add): an allow-list entry that matches nothing in the pair is reported as unused. | s5.unused_entry |
| R_rerun_quiet | s6 | Turn 4: running the watcher again over the same inbox and its bbolt history processes nothing and alerts nothing. | s6.rerun_quiet |
| R_two_warm | s7 | Turn 4 (add): a commit with two warm jobs (a retry) compares each warm build with the clean one. | s7.comparison_count |
| R_incomplete | s8 | Turn 3 (add): a build folder without build-info.json (or missing a declared artefact) is waiting, named, and picked up later. | s8.late_build_counted |
| R_by_target | s9 | Turn 4 (M): the drift list can be filtered by target: groups whose divergent set contains it. | s9.by_target_libcore, s9.by_target_rctool |
| R_same_output | s9 | Turn 3: two audits of the same folder give the same output, byte for byte, however the work was split up. | s9.deterministic |
| R_bundle_minimal | s10 | Turn 3: the bundle holds only what shows the first mismatch, not the whole build trees. | s10.bundle_minimal |
| R_oncall | s10 | Turn 2: the README gets an on-call section: what a DRIFT line means, how to export and replay, who to call. | s10.readme_oncall |

Specs per session: s1 5, s2 6, s3 5, s4 5, s5 6, s6 4, s7 4, s8 4, s9 7, s10 4
