# bendroute rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_retrigger_fifo | s1 | Turn 2-4: a repeated pitch before its note-off pairs first-in first-out (the first note-off ends the first note). | s1.notes_table, s1.retrigger_pairs_first_in_first_out |
| R_orphan_bend | s1 | Turn 3-5: a sidecar entry with no matching note is warned about with its tick and pitch, not silently dropped. | s1.orphan_bend_warned |
| R_bad_file | s1 | Turn 4-6: a cut-off MIDI file gives a clear error and exit code, never a panic. | s1.truncated_file_error |
| R_mcm | s2 | Turn 2: the file starts with the MPE configuration message on the manager channel (RPN 6 = member count) and RPN 0 = 48 on every member channel. | s2.mpe_configuration |
| R_mpe_file | s2 | Turn 2: the routed take is written as an MPE MIDI file with each note's bend messages on its own channel at a range of 48 semitones, and `dump` lists a file's events as CSV. | s2.bend_values_on_member |
| R_bend_in_chord | s3 | Turn 2: one string bent on its own inside a whammy chord gets its own channel; the rest still share. | s3.strums_assignment |
| R_upper_zone | s4 | Turn 3-5: an upper zone (manager 16) uses member channels 15 downwards, the one next to the manager first. | s4.upper_zone_two_members |
| R_bad_zone | s4 | Turn 4-6: a zone with no member channels (or more than 15) is refused with a clear message. | s4.zero_member_zone_refused |
| R_release_ceil | s5 | Turn 1: release ms -> ticks at the file tempo, rounded up; the channel is busy until note-off + release. | s5.pad_release_assignment |
| R_clamp_report | s6 | Turn 3-5: bends beyond the new range are clamped (16383 / 0) and listed with their tick. | s6.clamps_listed |
| R_odd_block | s7 | Turn 5: odd block sizes (441) and a tempo change mid-song give the same output too. | s7.block_441_assignment |
| R_pin_conflict | s8 | Turn 3: a pinned note that would clash with a differently bent note already on its pin is placed elsewhere and reported as unpinned. | s8.band_pinned_assignment, s8.pin_conflict_reported |
| R_totals | s9 | Turn 2: the report ends with totals: notes, ok, flat, dropped. | s9.stress_totals |
| R_replay_names | s10 | Turn 2: replay prints one line per case with its ticket id and pass/fail. | s10.replay_names_cases |
| R_replay | s10 | Turn 2: a replay command runs every case of the pack and exits 0 when all pass. | s10.replay_passes |

Specs per session: s1 7, s2 4, s3 4, s4 5, s5 4, s6 5, s7 5, s8 3, s9 3, s10 4 (total 44)
