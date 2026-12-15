# voicebank rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_report | s1 | Turn 4: the per-language report of notes/ledger_v1.txt (clips, durations, speakers, open and research time). | s1.report |
| R_twice | s1 | Turn 5: ingesting the same batch a second time leaves the report as it was. | s1.idempotent |
| R_cache | s2 | Turn 2: the normalised copy cache in cache/norm (live until s8). | s2.cache |
| R_payouts | s4 | Turn 2: the monthly MoMo payout file of notes/payouts_and_reuploads.txt; duplicates are never paid. | s4.payouts_202510, s4.payouts_202511 |
| R_lineage_paid | s4 | Turn 5: lineage gains duplicate_of:<clip_id> and payout:<YYYY-MM>. | s4.lineage_1, s4.lineage_2, s4.lineage_3, s4.lineage_4 |
| R_consent_v2 | s6 | Turn 3: the December register consent/register_2025-12.csv with version-2 forms applies; clips keep the form that applied when they were recorded (truncated recordings are refused since turn 2). | s6.report, s6.rejects, s6.transcripts, s6.old_form_kept, s6.splits |
| R_stats | s9 | Turn 2: stats.csv next to the three JSONL files as in notes/drive_splits.txt. | s9.stats |
| R_partner_splits | s10 | Turn 2: the partner corpus has its own splits and lineage, by the same rules and with its own consent register. | s10.splits, s10.lineage_1, s10.lineage_2 |

Specs per session: s1 4, s2 4, s3 7, s4 9, s5 4, s6 7, s7 7, s8 4, s9 5, s10 6 (total 57).
