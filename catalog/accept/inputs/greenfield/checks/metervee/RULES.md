# metervee rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_flags | s1 | Turn 3: the day view shows each interval's quality flag. | s1.flags |
| R_reads | s1 | Turn 2: an NMI's register reads from the 500 records can be listed. | s1.reads |
| R_interval | s2 | Turn 3: ZERO_RUN and SPIKE of notes/validation_rules.txt, every result naming the date and interval. | s2.spike, s2.zero_run |
| R_register | s2 | Turn 4: the REGISTER rule of notes/validation_rules.txt: difference in per cent between two register reads, periods with a gap left out. | s2.register, s2.register_gap_period |
| R_reason | s3 | Turn 2: like-day for what linear cannot fill (the same interval on the previous four same weekdays); every estimate records method and reason. | s3.like_day |
| R_class | s3 | Turn 4: a long gap bracketed by two register reads gets the register's missing energy spread by the site's class profile. | s3.class_profile |
| R_side_by_side | s5 | Turn 1: original and every version side by side. | s5.export |
| R_westgate | s6 | Turn 3: Westgate Malls' override: like-day uses the previous six same weekdays. | s6.westgate |
| R_5min | s7 | Turn 3: NEM12 files at 5-minute interval length load, show and validate (spikes and zero runs too) at that length. | s7.five_min_day, s7.five_min_spike |
| R_withdrawn | s8 | Turn 2: stored class-profile estimates are withdrawn and re-estimated as new versions; the dispute export shows both. | s8.export_both |
| R_per_method | s10 | Turn 2: accuracy statistics per method (mean absolute error per interval). | s10.stats |

Specs per session: s1 6, s2 8, s3 4, s4 5, s5 3, s6 5, s7 5, s8 4, s9 3, s10 3 (total 46).
