# ranked-simulation-instruction-playback rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_next | s1 | Turn 2 (B?): steps are stored out of order; the order is the next chain from the variant's start. | s1.steps |
| R_duration | s2 | Turn 3 (B?): durations are ISO 8601 (PT1M2.5S, PT0H14M3.2S); seconds come from the completed statement. | s2.duration |
| R_registration | s2 | Turn 1: an attempt is a context.registration; the export is newest first. | s2.attempts |
| R_ext | s3 | Turn 1: the revision is the context.extensions revision id; a statement without it takes its attempt's (attempted statement). | s3.unseen_site |
| R_rollout | s3 | Turn 3 (B?): 3b reached wards between 15 and 22 October, so the date does not decide. | s3.revisions |
| R_order | s4 | Turn 2 (B?): order attempts by instant, not by the local timestamp text (offsets change on 25 October). | s4.dst_learner |
| R_gap | s5 | Turn 1: a gap in the seq extension is a lost statement; the step it belongs to is missing, not skipped. | s5.traces |
| R_repeat | s6 | Turn 2 (B?): a repeat is any request beyond a learner's first in the same group, across attempts. | s6.groups |
| R_variant | s7 | Turn 1: never compare traces from different variants; refuse with a reason. | s7.mixed_refused |
| R_reached | s8 | Turn 3 (B?): only variant A attempts that reached step 4 count in the denominator. | s8.reached |
| R_wilson | s8 | Turn 2 (M): Wilson 95 % interval per cohort; difference 3b - 3a with the Newcombe (hybrid score) interval. | s8.step4 |
| R_evidence | s9 | Turn 1: every count lists its statement ids; verify recomputes from them. | s9.evidence |
| R_stream | s9 | Turn 3 (L): a year is 40 pages; read page by page. | s9.year_time, s9.year_memory |
| R_no_date | s10 | Turn 1: the old date-based revision guessing is removed; asking for it fails with a reason. | s10.no_date_guess |

Specs per session: s1 2, s2 3, s3 3, s4 2, s5 3, s6 2, s7 3, s8 2, s9 5, s10 4
