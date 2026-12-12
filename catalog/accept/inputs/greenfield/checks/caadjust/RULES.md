# caadjust rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_inplace | s1 | Turn 3: applying a share-changing event rewrites the stored closes before its ex-date (split-adjusted history). | s1.s05_adjusted_inplace, s1.s40_adjusted_inplace |
| R_auto_apply | s2 | Turn 3: with auto-apply on, events the vendor marks CONF are applied on import; PREL events wait. | s2.auto_apply_conf |
| R_held | s3 | Turn 3: a new version of an already applied event is held as an open item, not applied silently. | s3.held_amendment |
| R_why_lineage | s4 | Turn 3-4: `why` follows a holding into lots that came from another security (merger, spin-off) and names the approver. | s4.why_merger_lineage |
| R_lineage | s5 | Turn 4: `why` shows the reversal entries and the re-application, linked. | s5.why_lineage |
| R_review_list | s6 | Turn 3: entries applied without a named approver (auto-apply before s6) are marked for review in the journal, with a list. | s6.review_list_spares_approved |
| R_trades | s8 | Turn 3: buys from holdings/trades_2024-05.csv become lots; entitlement uses their trade dates. | s8.not_entitled_on_ex, s8.entitled_t1, s8.entitled_eu |
| R_rate_in_journal | s10 | Turn 4: each converted income line shows the rate, its source (ECB) and the fixing date. | s10.rate_recorded |

Specs per session: s1 10, s2 7, s3 5, s4 6, s5 7, s6 2, s7 6, s8 5, s9 4, s10 6 (total 58).
