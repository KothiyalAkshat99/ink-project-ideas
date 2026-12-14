# geezeval rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_wer | s1 | Turn 2: WER on tokens, punctuation marks as their own tokens. |  |
| R_sera | s2 | Turn 3: SERA transliteration of reference and output in the line view, from notes/sera_table.tsv, for the Leipzig collaborators. | s2.sera |
| R_pairs | s4 | Turn 2: the most frequent confusion pairs under each class. |  |
| R_sheet | s7 | Turn 2: a contact sheet of the worst lines' crops. |  |

Specs per session: s1 5, s2 5, s3 4, s4 3, s5 5, s6 3, s7 4, s8 3, s9 3, s10 4 (total 39).
