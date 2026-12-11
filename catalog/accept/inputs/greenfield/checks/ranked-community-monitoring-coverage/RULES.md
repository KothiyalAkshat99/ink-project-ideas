# rivercover rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_consent | s5 | Turn 1: names only with consent; README_programme.txt states the rule. | s5.no_withheld_names |
| R_release_pack | s10 | Turn 1: release folder with README and a coverage chart (PNG). | s10.readme_and_chart |

Specs per session: s1 3, s2 4, s3 3, s4 4, s5 2, s6 2, s7 2, s8 2, s9 4, s10 5
