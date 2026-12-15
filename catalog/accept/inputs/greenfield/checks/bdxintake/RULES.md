# bdxintake rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_eskdale | s1 | Turn 4: Eskdale's (C17) May file goes through its own profile and gets the same report. | s1.c17_bom |
| R_kittiwake | s1 | Turn 2: Kittiwake's (C11) May file goes through its own profile and gets the same report. | s1.c11_semicolon |
| R_greystone | s2 | Turn 4: Greystone's (C26) May workbook goes through its own profile, with its title block and its dates and amounts typed as text; the accepted rows can be listed in the desk's fields. | s2.c26_text, s2.c26_dates |
| R_mercia | s2 | Turn 2: Mercia's (C21) May workbook goes through its own profile; the rows under its data are not risks. | s2.c21_total |
| R_autocorrect | s3 | Turn 3: a net premium wrong by no more than 1 % of gross is corrected by the tool and the row marked as corrected; bigger differences stay rejected. | s3.c11 |
| R_corrections_log | s3 | Turn 4: every correction is kept in a log (file, certificate, field, old, new) that can be printed. | s3.c03_corrected |
| R_age | s5 | Turn 4: open items show their state (unanswered, or explained and waiting for an underwriter) and their age in days since the pack went out. | s5.age |
| R_override | s6 | Turn 3: a per-file date-order override, recorded with the file. | s6.july_override |
| R_movements | s7 | Turn 2: the claims summary shows paid in the month, outstanding, and the change in incurred against the month before, per partner. | s7.paid, s7.incurred, s7.c17 |
| R_load_time | s9 | Turn 2: a full load of the history has to stay reasonable (under two minutes), with the time before and after shown. | s9.timing |
| R_convert | s10 | Turn 3: a partner's v1 file is converted to a v2 CSV. | s10.convert |

Specs per session: s1 6, s2 6, s3 4, s4 4, s5 3, s6 4, s7 5, s8 4, s9 5, s10 5 (total 46).
