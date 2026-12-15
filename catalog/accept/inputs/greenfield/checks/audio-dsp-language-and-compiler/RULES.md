# audio-dsp-language-and-compiler rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_input | s1 | Turn 2: a patch can process an input WAV (`in`): delay1 on the impulse file, gain_half on the 1 kHz tone | s1.delay_one_sample, s1.gain_half_peak, s1.silence_stays_silent |
| R_feedback | s1 | Turn 5: a signal can use its own past values (y@4800) for feedback | s1.echo_second_tap, s1.echo_third_tap |
| R_parse_errors | s1 | Turn 7: a patch with a mistake gives an error naming the line | s1.parse_error_line |
| R_bank_fast | s3 | Turn 3: the 64-section bank on the 10 s noise file renders compiled in a few seconds | s3.bank64_fast |
| R_block_independent | s3 | Turn 4: the block size never changes a sample | s3.block_1_same, s3.block_64_same, s3.block_sizes_agree |
| R_events_compiled | s4 | Turn 2: the compiled engine applies events at the same samples as the evaluator | s4.compiled_same_steps |
| R_tie_order | s4 | Turn 3: two events at the same sample apply in the order they are written | s4.same_sample_order |
| R_reload_error_line | s5 | Turn 3: a failed reload reports the line of the error | s5.state_error_line |
| R_screenshot | s5 | Turn 4: the live session can write a PNG of the scope view without a display | s5.screenshot |
| R_spectrum | s6 | Turn 3: a spectrum command lists the strongest bins of a file | s6.spectrum_bin32, s6.spectrum_offbin |
| R_steal | s7 | with all voices busy the oldest note is stolen and the newer one keeps sounding | s7.steal_oldest |
| R_guard | s8 | Turn 3: an option replaces non-finite values with 0 and still reports where they came from | s8.guard_mode |
| R_host_info | s9 | Turn 5: the host prints the patch's channels, rate and latency | s9.host_reports |
| R_param_rename | s10 | Turn 2: a preset saved with an old parameter name loads with the value mapped and a note | s10.old_preset_mapped, s10.mapping_reported |
| R_package | s10 | Turn 4: a patch can be packaged with its modules and rendered from the package alone | s10.package_renders |
