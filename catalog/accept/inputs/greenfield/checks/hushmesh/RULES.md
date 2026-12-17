# hushmesh rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_seen | s1 | Turn 3: `hushmesh seen`: who has read my messages (docs/START.md, "Who has seen it"). | s1.seen |
| R_help | s1 | Turn 4: `help` and `calm` (docs/START.md, "Help"). | s1.help |
| R_words | s2 | Turn 3: `words`: five groups of digits per member (docs/GROUPS.md, end). | s2.words |
| R_fix | s3 | Turn 3: `fix`, only of one's own messages (docs/ORDER.md, "fix"). | s3.fix, s3.fix_other |
| R_needs | s3 | Turn 4: `need`, `go`, `needs` (docs/ORDER.md, "Who goes?"). | s3.needs, s3.everything |
| R_max | s4 | Turn 3: `--max`: what goes first when not all fits (docs/SMALL.md, end). | s4.max1, s4.max2, s4.max3, s4.max4, s4.max_for |
| R_twice | s5 | Turn 3: several removals, and what the removed write afterwards (docs/OUT.md). | s5.twice |
| R_add | s5 | Turn 4: `add` (docs/OUT.md). | s5.hina, s5.hina_out |
| R_flood | s7 | Turn 3: limits for strangers, and sealed things whose key comes later (docs/HOSTILE.md, "Floods"). | s7.flood, s7.late |
| R_file | s8 | Turn 3: `--words FILE` wins over words.txt, and wrong files are named with their line (docs/TONGUES.md). | s8.bad, s8.file |
| R_v2 | s9 | Turn 3: groups in which all have card 2 use version 2, and go back when an old phone comes in (docs/V2.md). | s9.allnew, s9.hajicomes |
| R_renew | s9 | Turn 4: `renew`, and `places` (docs/V2.md). | s9.renew, s9.places |
| R_night | s10 | Turn 3: lines longer than 64 characters, and another day than the first (docs/HANDOVER.md). | s10.wide, s10.night |
