# tallyroom rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_mistakes | s1 | Turn 3: ballots with mistakes count as far as they are clear (docs/COUNT.md, "Ballots with mistakes"). | s1.wrong |
| R_box | s1 | Turn 5: `--by-box` (docs/COUNT.md, end). | s1.by_box |
| R_decided | s2 | Turn 3: `N.decided.txt` (docs/TYPING.md, "Decided"). | s2.decided_match, s2.decided |
| R_printed | s2 | Turn 4: `printed:` (docs/TYPING.md, end). | s2.printed |
| R_short | s3 | Turn 3: `--short`: two decimals, cut (docs/COMMITTEE.md). | s3.short |
| R_back | s3 | Turn 4: `withdrawn:` (docs/COMMITTEE.md, end). | s3.back, s3.back_chair |
| R_notice | s4 | Turn 3: `tallyroom notice`: for the door, no numbers, no losers (docs/QUEUE.md, "For the door"). | s4.notice, s4.notice_chair, s4.notice_one |
| R_pile | s5 | Turn 3: `pile`: all ballots that lie with somebody in a round (docs/FOLLOW.md, "The other way round"). | s5.pile1, s5.pile2, s5.pile3, s5.pile4 |
| R_boxes | s6 | Turn 3: `tallyroom boxes`: which box is closed and by whom (docs/SILENCE.md, end). | s6.boxes, s6.boxes_open |
| R_each | s7 | Turn 3: `--each`: the number for every loser (docs/CLOSE.md, end). | s7.each, s7.each_chair, s7.each_looks |
| R_words | s8 | Turn 3: `tallyroom rules`: one sentence per rule for the meeting (docs/RULES.md, "In words"). | s8.words1, s8.words2 |
| R_ties | s8 | Turn 4: `ties: earlier` (docs/RULES.md). | s8.earlier, s8.batho, s8.earlier_chair, s8.close |
| R_verify | s9 | Turn 3: `tallyroom verify` against published.csv (docs/YEARS.md, "verify"). | s9.verify2019, s9.verify2016, s9.verify_sample, s9.verify2022, s9.verify_wrong, s9.verify_exact, s9.words |
| R_read | s10 | Turn 3: `--read`: what the hall heard against what was typed (docs/SAMPLE.md, "What they read"). | s10.read, s10.read_tiny, s10.same, s10.stranger |
