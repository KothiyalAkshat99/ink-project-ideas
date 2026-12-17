# rainyday rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_lines | s1 | Turn 3: lines can have `from M`, `until M` and `with aguinaldo` behind a comma, as docs/PRICES.md says. |  |
| R_prices | s1 | Turn 5: `prices P%` and `follows prices [every N months]`: the index and the amounts are rounded the way docs/PRICES.md says. | s1.run_prices, s1.run_p1, s1.run_p2, s1.run_p3 |
| R_prices2 | s2 | Turn 3: an idea can change inflation itself: `set prices P%`, also `from M` (docs/IDEAS.md). | s2.night, s2.ideas_v1, s2.ideas_v2, s2.ideas_v3 |
| R_calm | s2 | Turn 5: `rainyday calm FILE`, one number from 0 to 10 per idea, and `wish calm N` in plans and ideas, as docs/CALM.md says. | s2.calm, s2.calm_2, s2.wishes |
| R_dollars | s3 | Turn 3: the drawer: `dollars`, `dollar`, amounts in dollars, `buy`, `sell dollars when short`, as docs/DOLLARS.md says. | s3.run_d1, s3.run_d2, s3.run_d3, s3.run_d4, s3.flat |
| R_month | s3 | Turn 5: `rainyday month FILE YYYY-MM` shows every movement of one month and what is left (docs/DOLLARS.md, "Where did July go"). | s3.month_flat, s3.month_d1 |
| R_detail | s4 | Turn 3: key `d` opens and closes the movements of the month under the cursor below the chart: an empty line, then the lines of `month` without the two `=` lines, each two spaces in. | s4.detail, s4.detail_off |
| R_worlds | s6 | Turn 3: `rainyday worlds FILE`: for every idea (order and spaces as in `ideas`) how it does in each world of the folder, worlds in alphabetical order: `base | flor: short in 2027-09 | nico: never short`. | s6.worlds |
| R_months | s6 | Turn 5: a world file can have single months, `2027-02 prices 3,1%`, which count for that month only, whatever the other lines say (docs/WORLDS.md). | s6.press, s6.paper, s6.paper_set |
| R_lose | s7 | Turn 3: a storm can also be a person without work: `maybe 1% without flor for 5 months` (docs/STORMS.md). | s7.certain |
| R_hand | s8 | Turn 3: `wish N months in hand` in plans and ideas (docs/WISHES.md). | s8.in_hand |
| R_each | s9 | Turn 3: `rainyday each FILE:IDEA`: for every change of the idea and of those it starts from (not wishes), in the order of the file, `without CHANGE (IDEA): never short` or `...: short in 2027-09`. | s9.each_21, s9.each_31 |
| R_spare | s10 | Turn 3: `rainyday spare FILE:IDEA [--from M]`: the largest extra spending per month, in whole thousands of pesos, the same every month (from M on), with which no month is short: `241.000 pesos a month`, or `nothing to spare`. | s10.spare, s10.spare_from, s10.spare_none |
