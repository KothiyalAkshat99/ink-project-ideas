# atollgen rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_at | s1 | Turn 3: `atoll at SEED X Y` prints the height of one cell. | s1.at |
| R_rain | s2 | Turn 4: `[rain]`: more rain on the side of the mountain that looks to the trade wind. | s2.rain, s2.rain_other |
| R_islands | s3 | Turn 4: `atoll islands SEED --box X,Y,W,H` lists the islands of a box as in docs/regions/REGIONS.md. | s3.islands, s3.islands_small |
| R_seen | s4 | Turn 3: `atoll seen DIR` prints how many cells they have seen and how many of them are land. | s4.seen |
| R_names | s5 | Turn 4: every place has a name that can be said at the table, as in docs/history/names.txt. | s5.names |
| R_rename | s6 | Turn 3: `atoll change DIR YEAR rename PLACE NAME`: the same place with another name. | s6.rename |
| R_places | s7 | Turn 3: `--places yes` adds `[places]`, the number of living places in each block. | s7.places |
| R_oldnames | s8 | Turn 3: `atoll oldnames SEED --box X,Y,W,H` prints what the places were called before, as in docs/names/NAMES.md. | s8.oldnames |
| R_lift | s9 | Turn 3: `atoll lift DIR X Y` lets a known island have its reefs. | s9.lift |
| R_foot | s10 | Turn 3: `--on foot` goes only over land. | s10.none, s10.foot |
