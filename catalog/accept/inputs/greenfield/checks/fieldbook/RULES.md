# fieldbook rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_finds | s1 | Turn 2: the find bags export as a CSV of their own, one row per bag. | s1.finds |
| R_bundle_back | s2 | Turn 4: write one bundle from the notebook for the tablets to take in the morning (notes/bundles.txt). | s2.roundtrip |
| R_sheet | s4 | Turn 3: the printed context sheet (fieldbook sheet), Arabic values wrapped in isolates as in notes/arabic_text.txt. | s4.sheet_C2001, s4.sheet_C2002, s4.sheet_C2003, s4.sheet_C2005 |
| R_sequence | s5 | Turn 3: the sequence line and the phase warnings of notes/harris_matrix.txt, so the text is complete. | s5.harris |

Specs per session: s1 5, s2 6, s3 8, s4 13, s5 5, s6 6, s7 4, s8 4, s9 7, s10 5 (total 63).
