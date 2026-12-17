# longrun rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pause | s2 | Turn 3: pauses do not count: running time, "stopped", splits (docs/WEEKS.md, "Pauses"). | s2.weeks, s2.pause1, s2.pause2, s2.pause_open |
| R_streak | s2 | Turn 5: `longrun streak`: days in a row, the best, and the days in streak.txt (docs/WEEKS.md, "Days in a row"). | s2.streak1, s2.streak2, s2.streak3 |
| R_mend | s3 | Turn 3: `longrun mend FILE OUT` writes a clean file that shows the same (docs/DAMAGED.md, "mend"). | s3.mend, s3.mend_there |
| R_all | s3 | Turn 5: `weeks` and the rest read damaged files too and name on stderr those that are no runs (docs/DAMAGED.md). | s3.weeks_damaged |
| R_two | s4 | Turn 3: two runs on a day, and form for a folder with long gaps (docs/FITNESS.md). | s4.few |
| R_there | s5 | Turn 3: an old run found again or deleted is worked in from its day on (docs/BOOK.md). | s5.gone_stats, s5.gone, s5.found, s5.found_stats |
| R_rest | s6 | Turn 3: `longrun rest FOLDER --today D` (docs/REST.md, "rest"). | s6.rest1, s6.rest2, s6.rest3, s6.rest4, s6.rest5 |
| R_more | s7 | Turn 2: more histories: whatever was missed or run too much, no limit of docs/COACH.md is broken. | s7.plan_r08, s7.plan_r09, s7.plan_r10 |
| R_group | s8 | Turn 3: `longrun group FOLDER --today D`, one line per runner (docs/LIMITS.md). | s8.group |
| R_heart | s8 | Turn 5: `heart A B C D` in limits.txt: other borders, other loads, and a book made with the old ones is old (docs/LIMITS.md). | s8.plan_kiprop, s8.form_kiprop |
| R_each | s9 | Turn 3: `--year` and `--each` (docs/BEST.md, end). | s9.each, s9.year |
| R_parts | s10 | Turn 3: more than 160 characters: several messages, cut only between lines (docs/MESSAGE.md). | s10.big |
| R_letters | s10 | Turn 4: letters that a phone with buttons cannot show (docs/MESSAGE.md, last line). | s10.group |
