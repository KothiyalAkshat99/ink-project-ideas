# ranked-review-code-change-alignment rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_file_scope | s1 | Turn 4 (add): lines outside every function are listed per file as "file scope", not dropped. | s1.file_scope |
| R_tag_continuation | s2 | Turn 2 (B?): a tag list ending with a comma continues on the next comment line (CS-7.3). | s2.continuation |
| R_obsolete | s2 | Turn 4 (add): requirements whose SRS status is Obsolete are flagged. | s2.obsolete |
| R_suite_match | s3 | Turn 2 (B?): JUnit test cases are matched by suite (test file) and name; test_init_defaults exists in several files. | s3.same_name_other_file, s3.rerun_report |
| R_req_flag | s4 | Turn 4 (add): a requirement whose changed functions have added lines that never ran says so on its line. | s4.requirement_flag |
| R_lost_verification | s5 | Turn 6 (add): a requirement that had tests before the PR and has none after it is reported (verification removed). | s5.verification_removed |
| R_count_generic | s6 | Turn 4 (M): a --count-generic style what-if view in which generic tests count, marked as such. | s6.what_if |
| R_latest_rev | s7 | Turn 3 (B?): a protocol is judged by its latest revision in the list. | s7.latest_revision |
| R_list | s7 | Turn 4 (add): list the recorded exceptions with requirement, protocol, owner, date. | s7.list |
| R_stale | s8 | Turn 3 (add): earlier exceptions are carried over to v2, except that one goes stale when a function implementing its requirement changed in the new commits. | s8.kept_decision, s8.stale_decision |
| R_v2_gate | s8 | Turn 2 (add): the gate for the amended PR, with requirements, statuses, coverage and untraced functions taken from the v2 diff, tree and reports, nothing left from v1. | s8.fixed_test, s8.new_untraced, s8.now_executed |
| R_resume | s9 | Turn 3 (reliability): a run killed half-way resumes from its progress file without redoing finished PRs, same totals. | s9.resume |
| R_bad_inputs | s9 | Turn 4 (M): the PRs whose files are missing or broken are named, listed at the end. | s9.bad_inputs_named |
| R_minute | s9 | Turn 2 (L): the release run fits into the one minute the Jenkins stage allows. | s9.fast |
| R_no_count_generic | s10 | Turn 2 (remove): the what-if switch that counted generic tests is dropped with a clear message. | s10.no_count_generic |
| R_readme | s10 | Turn 6 (wrap): a README for reviewers: how to run the gate on a PR, record a bench exception and read the report. | s10.readme |

Specs per session: s1 8, s2 8, s3 6, s4 5, s5 5, s6 5, s7 7, s8 6, s9 5, s10 6
