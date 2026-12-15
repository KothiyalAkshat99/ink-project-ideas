# caadjust rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_inplace | s1 | Turn 5: applying a share-changing event rewrites the stored closes before its ex-date (split-adjusted history). | s1.s05_adjusted_inplace, s1.s40_adjusted_inplace |
| R_splits | s1 | Turn 2: splits and reverse splits are approved by a named person and applied to the lots, fractions paid as cash in lieu, with journal entries. | s1.f01_s05_split, s1.f02_s12_fraction, s1.f19_s40_reverse, s1.f19_s40_cil |
| R_dividends | s1 | Turn 4: cash dividends are approved, applied and listed as cash per fund and security. | s1.f04_s43_dividend |
| R_auto_apply | s2 | Turn 4: with auto-apply on, events the vendor marks CONF are applied on import; PREL events wait. | s2.auto_apply_conf |
| R_rights | s2 | Turn 2: the rights issue with the funds' elections; subscribed shares as a new lot on the pay date, closes adjusted by TERP. | s2.f22_s47_subscribed, s2.f21_s47_lapsed, s2.s47_terp |
| R_held | s3 | Turn 3: a new version of an already applied event is held as an open item, not applied silently. | s3.held_amendment |
| R_why_lineage | s4 | Turn 4: `why` prints every adjustment to a holding, follows it into lots that came from another security (merger, spin-off) and names the approver. | s4.why_merger_lineage, s4.why_spinoff |
| R_spin | s4 | Turn 2: Pellston's spin-off, 1 for 3, with the issuer's basis split. | s4.spinoff_parent, s4.spinoff_child |
| R_lineage | s5 | Turn 4: `why` shows the reversal entries and the re-application, linked. | s5.why_lineage |
| R_review_list | s6 | Turn 3: entries applied without a named approver (auto-apply before s6) are marked for review in the journal, with a list. | s6.review_list_spares_approved |
| R_old_config | s6 | Turn 2 (M): a config or option that still asks for auto-apply is refused with a message that it was removed. | s6.auto_apply_refused |
| R_client_report | s7 | Turn 3: F12's month-end holdings valued at the published closes. | s7.f12_as_published, s7.f12_usd_total, s7.f12_after_spin |
| R_trades | s8 | Turn 3: buys from holdings/trades_2024-05.csv become lots; entitlement uses their trade dates. | s8.not_entitled_on_ex, s8.entitled_t1, s8.entitled_eu |
| R_rate_in_journal | s10 | Turn 4: each converted income line shows the rate, its source (ECB) and the fixing date. | s10.rate_recorded |

Specs per session: s1 10, s2 7, s3 5, s4 6, s5 7, s6 2, s7 6, s8 5, s9 4, s10 6 (total 58).
