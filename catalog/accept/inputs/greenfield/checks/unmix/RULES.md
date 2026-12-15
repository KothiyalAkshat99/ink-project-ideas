# unmix rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_affected | s1 | Turn 2: affected area per field (pixels with necrotic >= 0.20, in ha). | s1.affected |
| R_pixels | s1 | Turn 4: the pixels used and the coverage are shown next to each field's score. | s1.pixels |
| R_signal | s2 | Turn 2: the UITBREIDING signal per field against its own previous flight. | s2.changes, s3.no_false_signal, s5.changes, s6.changes |
| R_report | s2 | Turn 3: the weekly growers' report of the last flight, written by the agreement in notes/weekrapport_formaat.txt, teler and telefoon included. | s2.report_format, s2.report_contacts |
| R_records | s7 | Turn 2: the explanation names each spectrum's splib07 record number. | s7.explain_records |
| R_centroid | s10 | Turn 4: each Feature also carries the area-weighted centroid of its polygon, holes excluded. | s10.centroids |
| R_trend | s10 | Turn 2: each Feature also carries the trend from its two latest scored flights and the affected ha, as the FMS spec defines them. | s10.latest_trend |

Specs per session: s1 7, s2 5, s3 5, s4 4, s5 6, s6 4, s7 5, s8 3, s9 4, s10 5 (total 48).
