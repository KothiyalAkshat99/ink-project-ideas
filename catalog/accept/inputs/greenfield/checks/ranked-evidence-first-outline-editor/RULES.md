# ranked-evidence-first-outline-editor rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_narrative | s1 | Turn 3 (B?): narrative citations (@key [p. 4]) and author-suppressed ones ([-@key, p. 3]) count too. | s1.narrative |
| R_unknown_key | s1 | Turn 4: a key that is not in refs.json is reported with its line. | s1.unknown_key |
| R_found_on | s2 | Turn 3: when a quote is in the source but on another page, say which printed page. | s2.found_on |
| R_closest | s3 | Turn 4 (add): for a quote that is not found, show the closest passage on the cited page and how close it is. | s3.closest_passage |
| R_rounded | s4 | Turn 3: "about 7 per cent" against 7.3 on the page is rounded, not wrong; list it separately. | s4.number_status |
| R_strict | s4 | Turn 5: a --strict switch that treats rounded numbers as mismatches (for the final review). | s4.strict |
| R_claim_summary | s5 | Turn 4: a one-line count per section of claims and how many are cited, for the review meeting. | s5.claim_summary |
| R_hedges | s6 | Turn 3: flag claims where a hedge (may, around, appears to, is likely to, up to, about, suggests that, probably) was dropped. | s6.compare_new_side |
| R_removed | s6 | Turn 4: claims of the older draft that are gone are listed too. | s6.compare_all |
| R_moved_page | s7 | Turn 3: text that is still there but moved page (Box 1 inserted after p. 5) is "moved" with the new page, not "changed". | s7.revision_all |
| R_cache | s8 | Turn 3: a second run with nothing changed is at least five times faster (cached source index). | — |
| R_critic | s9 | Turn 3: an annotated copy; comments go in as CriticMarkup {>> ... <<} right after the problem, so her editor sees them in VS Code. | s9.annotated_markers, s9.annotated_keeps_text |
| R_config_hedges | s10 | Turn 1: hedge words, claim div name, source folders and number tolerance come from quotecheck.yaml. | s10.default_hedges, s10.extra_hedge |
| R_strict_removed | s10 | Turn 3: --strict is gone (rounding policy now lives in the config); using it says so. | s10.strict_refused |

Specs per session: s1 6, s2 4, s3 4, s4 4, s5 4, s6 4, s7 4, s8 4, s9 3, s10 5
