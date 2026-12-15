# geezeval rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_wer | s1 | Turn 4: WER on tokens, punctuation marks as their own tokens. |  |
| R_cer | s1 | Turn 2: CER of a model output against a v1 eval set. | s1.unknown_ids |
| R_quality | s1 | Turn 5: CER and WER per page quality as well as overall. | s1.cer_am |
| R_line | s2 | Turn 2: a line view that shows reference, output and the edits of one line id. | s2.line_view |
| R_report | s2 | Turn 3: the comparison of two models as a Markdown report with both models' scores. | s2.report |
| R_sera | s2 | Turn 5: SERA transliteration of reference and output in the line view, from notes/sera_table.tsv, for the Leipzig collaborators. | s2.sera |
| R_pairs | s4 | Turn 3: the most frequent confusion pairs under each class. |  |
| R_convert | s5 | Turn 3: a convert command turns a v1 set into a v2 file that keeps every line and scores the same. | s5.convert, s5.convert_same |
| R_gallery | s7 | Turn 2: an error gallery that cuts the lines with errors out of the page images as PNG crops. | s7.gallery |
| R_sheet | s7 | Turn 4: a contact sheet of the worst lines' crops. |  |
| R_et_date | s10 | Turn 2: the gate report is dated in the Ethiopian calendar with month name, day and year. | s10.gate_date |

Specs per session: s1 5, s2 5, s3 4, s4 3, s5 5, s6 3, s7 4, s8 3, s9 3, s10 4 (total 39).
