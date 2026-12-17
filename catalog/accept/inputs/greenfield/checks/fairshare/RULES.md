# fairshare rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_will | s1 | Turn 3: what was given by will (docs/TURNS.md, "The will"). | s1.will |
| R_look | s1 | Turn 4: `look`: what everybody thinks of every share (docs/TURNS.md, end). | s1.look, s1.look_five, s1.missing, s1.twice |
| R_read | s2 | Turn 3: `fairshare wishes`: what was understood, to read it back (docs/FORMS.md, end). | s2.read, s2.read_one, s2.read_forms |
| R_together | s3 | Turn 3: things that belong together (docs/PROMISE.md, end). | s3.together, s3.three |
| R_paid | s4 | Turn 3: `paid.txt`: what is still open (docs/LEVEL.md, end). | s4.paid, s4.all |
| R_closed | s5 | Turn 3: `closed:`: somebody does not open (docs/SEALED.md, end). | s5.closed, s5.never |
| R_after | s6 | Turn 3: `after`: gifts (docs/NOMONEY.md, "A round of giving"). | s6.after1, s6.after2, s6.after3, s6.after_wrong |
| R_least | s7 | Turn 3: `--at-least`: somebody must have a certain share (docs/BEST.md, end). | s7.least, s7.least_no |
| R_best | s8 | Turn 3: `best` for chores (docs/CHORES.md). | s8.best_vake, s8.best_c1, s8.best_c3 |
| R_weeks | s8 | Turn 4: `weeks` (docs/CHORES.md, "Every week"). | s8.weeks |
| R_why | s9 | Turn 3: `why`: one thing she did not get (docs/LETTER.md, end). | s9.why1, s9.why2, s9.why3, s9.why4, s9.why5, s9.why_b |
| R_pickup | s10 | Turn 3: `pickup`: who comes when (docs/PAPER.md, "Who comes when"). | s10.pickup1, s10.pickup2, s10.pickup3, s10.pickup4 |
