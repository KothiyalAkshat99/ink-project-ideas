# clockwatch rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_mute | s5 | Turn 3: `mute <host> --until <time>` keeps a host's alerts quiet; unacknowledged alerts escalate after 15 minutes. | s5.mute |

Specs per session: s1 6, s2 4, s3 4, s4 4, s5 6, s6 4, s7 4, s8 6, s9 4, s10 4 (total 46).
