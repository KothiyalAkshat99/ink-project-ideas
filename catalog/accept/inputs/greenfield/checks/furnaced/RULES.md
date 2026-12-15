# furnaced rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_register | s1 | Turn 2: recipes are stored with version and approval; the register lists them. | s1.register |
| R_diff | s1 | Turn 3: a diff between two versions of a recipe shows the changed setpoints and soak times. | s1.diff |
| R_list | s2 | Turn 3: the socket CLI lists runs with their load, recipe version and state. | s2.list |
| R_override | s3 | Turn 4: an override with a recorded reason lets a refused run start; the record carries the reason. | s3.override |
| R_extended | s5 | Turn 2: a soak with an excursion is extended by the time the load was out of band. | s5.extended |
| R_no_survey_warn | s6 | Turn 3: a furnace with no survey on record yet is warned, not blocked. | s6.no_survey |
| R_class_gate | s6 | Turn 3: a furnace whose class is too low or whose survey is overdue cannot start a recipe that needs a class. | s6.refuse_class, s6.allow_temper, s6.refuse_overdue |
| R_cert | s9 | Turn 3: a certificate data CSV per load (part, PO, recipe and version, soak start and end, load TC min and max in soak). | s9.cert |
| R_many | s10 | Turn 2: one daemon supervises several furnaces at the same time. | s10.f2_same |

Specs per session: s1 5, s2 5, s3 4, s4 3, s5 3, s6 6, s7 3, s8 4, s9 5, s10 3 (total 41).
