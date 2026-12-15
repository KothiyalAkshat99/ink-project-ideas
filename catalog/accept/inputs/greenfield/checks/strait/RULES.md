# strait rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_log | s1 | Turn 4: an event log (--log) with one line per event, local times. | — |
| R_summary | s1 | Turn 2: a summary per group as in notes/kurallar.md: ships, mean and max wait for all, southbound, northbound, restricted, dangerous, other. | s1.summary |
| R_pool | s2 | Turn 3: pilot and tug use over the day (busy minutes per pool) in the summary. |  |
| R_prio | s2 | Turn 2: passenger_priority = yes puts passenger ships first in the dispatch order (meeting note). | s2.priority |
| R_year_end | s3 | Turn 3: the year-end report of notes/gun_isigi.md: transits per local year and the ships waiting at local midnight on 31 December. | s3.year_end |
| R_generator | s4 | Turn 2: a seeded generator from data/trafik_oranlari.csv as in notes/senaryo_karsilastirma.md; the same seed gives the same traffic. | s4.generator, s4.same_seed |
| R_hook | s5 | Turn 1: a test hook (environment variable) that kills the process right after event k. |  |
| R_trace | s8 | Turn 2: --trace still prints the pending events in time order (for a day). |  |

Specs per session: s1 5, s2 4, s3 4, s4 6, s5 6, s6 5, s7 3, s8 3, s9 3, s10 3 (total 42).
