# wafersort rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_atdf | s1 | Turn 4: any STDF file can be written out as ATDF text for the test house's engineers. | s1.atdf |
| R_header | s1 | Turn 3: the summary names the lot, programme (job) and tester from the MIR. | s1.header |
| R_policy | s2 | Turn 4: the retest rule is a setting (not hard-coded), defaulting to the test house's last-result-counts. | s2.policy_setting |
| R_merge | s2 | Turn 2: a wafer's retest file is merged in, the last result of a die counting, with the yield before and after. | s2.retest_yield, s2.map_merged |
| R_site_die | s3 | Turn 2: in four-site files each result belongs to the die tested on its site, even with the sites interleaved. | s3.site_die |
| R_rev | s4 | Turn 3: lots are listed and trended by product and test-programme revision. | s4.revision |
| R_trend | s4 | Turn 3: a test's lot mean is shown lot by lot from the history. | s4.trend |
| R_stored | s5 | Turn 4: pattern flags are stored in the history with the wafer. | — |
| R_scratch_reticle | s5 | Turn 2: scratches and reticle repeats are flagged too, next to edge ring and centre cluster, on files from both testers. | s5.flags, s5.reticle_t2 |
| R_close | s6 | Turn 3: an excursion can be closed with a note and stays closed when the history is re-ingested. | — |
| R_company | s7 | Turn 2: under the company's policy a retest only counts when the first fail was continuity or IDDQ. | s7.company, s7.company_w2 |
| R_map_note | s10 | Turn 2: a trend that crosses a revision says which tests were mapped. | s10.map_named |

Specs per session: s1 7, s2 5, s3 5, s4 4, s5 4, s6 4, s7 4, s8 3, s9 3, s10 3 (total 42).
