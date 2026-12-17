# jamlink rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_send | s1 | Turn 3: `send`: from a wav to packets (docs/PACKETS.md, 1.4). | s1.loud, s1.short, s1.chunk, s1.stereo, s1.rate |
| R_who | s1 | Turn 4: several musicians in one recording: `who` and `--who` (docs/PACKETS.md, 1.5). | s1.who, s1.of, s1.two |
| R_lane | s2 | Turn 3: `lane`: second by second (docs/GRAPHS.md, 2.2). | s2.lane, s2.lane_gap, s2.lane_far |
| R_looks | s3 | Turn 3: `--stats`: how much work per tick (docs/LIVE.md, 3.1). | s3.looks, s3.looks_steps |
| R_gate | s4 | Turn 3: `send --gate` and kind 2 (docs/EVENING.md, 4.2). | s4.gate, s4.quiet, s4.quiet_graph |
| R_level | s4 | Turn 4: levels in evening.txt and their limits (docs/EVENING.md). | s4.two |
| R_bend | s5 | Turn 3: `bend` (docs/CLOCKS.md, 5.1). | s5.bend, s5.slow, s5.zero, s5.steep |
| R_without | s6 | Turn 3: `--without` (docs/SEATS.md, 6.2). | s6.without, s6.nobody |
| R_worst | s6 | Turn 4: `--worst` (docs/SEATS.md, 6.2). | s6.worst, s6.worst2 |
| R_hole | s7 | Turn 3: what is heard in a hole (docs/ROUGH.md, 7.2). | s7.holes, s7.quiet |
| R_looks7 | s7 | Turn 4: rubbish must not cost more work per tick (docs/LIVE.md, 3.1). | s7.live_looks |
| R_new | s7 | Turn 5: a new start (docs/ROUGH.md, 7.3). | s7.restart, s7.restart2 |
| R_breaths | s8 | Turn 3: `breaths` (docs/BREATH.md, 8.1). | s8.breaths, s8.runs, s8.never |
| R_level8 | s8 | Turn 4: `level` (docs/BREATH.md, 8.2). | s8.level, s8.steps |
| R_live9 | s9 | Turn 4: `live` and `mix` use the second copy (docs/TWICE.md, 9.1). | s9.live, s9.night |
| R_hello | s9 | Turn 3: `hello` and who gets it (docs/TWICE.md, 9.2). | s9.hello |
| R_page | s10 | Turn 3: `page` (docs/PAGE.md, 10.1). | s10.before, s10.after, s10.samedi |
| R_compare | s10 | Turn 4: `compare` (docs/PAGE.md, 10.2). | s10.compare, s10.itself, s10.nobody |
