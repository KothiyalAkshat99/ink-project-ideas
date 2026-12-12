# The legacy equivalency table (export from the old student system, 2019)

legacy/equivalency-export.csv, one row per equivalency, about 40,000 rows for 120 institutions:
ROW_ID, INST_CODE, INST_NAME, SUBJ, CRSE (the institution's course), CRSE_TITLE, EQUIV_SUBJ, EQUIV_CRSE (the
Westmark course), MIN_GRADE (blank = none), EFF_TERM, END_TERM (blank = open), COMBO_GRP (rows with the same group
are one many-to-one equivalency), NOTES.
Term codes: YYYY + 05 winter (quarter schools), 10 spring, 20 summer, 30 fall; 202330 = 2023FA.
Translate each row (or combination group) into a rule with id `L<ROW_ID>` (a group: the smallest ROW_ID) in a
rules file per institution. A row that cannot be translated goes to the report (row_id,reason), one line per row,
with one of these reasons:
- no-target: EQUIV_CRSE blank or TBD;
- unknown-target: the Westmark course does not exist in catalog/westmark-courses.csv;
- bad-term: EFF_TERM or END_TERM is not a valid term code;
- needs-review: NOTES asks for a person to decide (anything in NOTES);
- combo-mismatch: the rows of a combination group point at different Westmark courses (every row of the group);
- duplicate: the same institution, course, Westmark course and EFF_TERM as an earlier row (the later rows).
