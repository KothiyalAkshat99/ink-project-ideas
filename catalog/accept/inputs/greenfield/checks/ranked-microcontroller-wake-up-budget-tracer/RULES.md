# ranked-microcontroller-wake-up-budget-tracer rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_noreason | s1 | Turn 2 (B?): one wake line has no reason; count it as (none) and list it, do not drop it. | s1.counts |
| R_floor | s2 | Turn 3: the sleep floor is the median current, not the minimum. | s2.floor |
| R_fit | s3 | Turn 1: pair each D0 rising edge with its wake line and fit log time = offset + (1 + drift) x capture time. | s3.offset |
| R_guess | s3 | Turn 3: when D0 was not wired, --guess-offset lines up the first wake (removed again in s10). | — |
| R_window | s4 | Turn 1: a wake's charge is the samples while D0 is high for that wake (uC). | s4.by_reason |
| R_duty | s4 | Turn 3: the duty cycle, how much of the time the chip is awake. | s4.duty |
| R_same | s5 | Turn 1: each run is aligned on its own D0; compare per reason, 1.5 minus 1.4. | s5.compare |
| R_unattr | s6 | Turn 1: outside D0, runs over 50 uA (gaps up to 1 ms join) are unattributed; never folded into the nearest wake. | s6.unattributed |
| R_reset | s7 | Turn 3: after a boot banner, a new segment continues from the last line before the reset. | s7.segments |
| R_wrap | s7 | Turn 1: firmware 1.2 stamps with the 24-bit RTC: a stamp going backwards without a boot banner is a wrap (+512 s). | s7.counts_unchanged |
| R_model | s8 | Turn 1: the model in cell-notes.txt: derate per window by temperature, add self-discharge, field windows >= 99 % covered only. | s8.years |
| R_stream | s9 | Turn 1: stream the CSV; the median is kept without storing the samples. | s9.time |
| R_d0_required | s10 | Turn 3: D0 sync is mandatory now; --guess-offset is gone and a capture without D0 is refused with a reason. | s10.no_d0_refused |

Specs per session: s1 3, s2 3, s3 3, s4 3, s5 2, s6 3, s7 2, s8 2, s9 4, s10 3
