# guesswork rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cannot | s1 | Turn 3: observations that cannot all be true give one sentence and exit code 1, not an answer. | s1.cannot |
| R_fill | s4 | Turn 3: `guesswork fill OLD.gw` writes the missing rows out, changes nothing else, and the answers stay. | s4.fill_clinic, s4.fill_clinic_answers, s4.fill_thesis |
| R_houses | s5 | Turn 3: counts over many things (`how_many` over 60 houses) are worked out bit by bit too, within docs/BIG.md. | s5.houses, s5.houses_b, s5.houses_work |
| R_places | s6 | Turn 4: columns can be compared with each other and used in conditions, e.g. v.place == Bello. | s6.quality |
| R_sample | s7 | Turn 3: `guesswork sample MODEL --runs N --seed S` answers by trying, the same for the same seed. | s7.sample_close, s7.sample_household, s7.sample_same, s7.sample_other |
| R_cost | s8 | Turn 3: `cost` lines in the model and `--per-cost`, as the end of docs/NEXT.md says. | s8.triage, s8.per_cost |
