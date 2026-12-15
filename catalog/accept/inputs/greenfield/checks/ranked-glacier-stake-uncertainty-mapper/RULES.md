# stakeflow (ranked-glacier-stake-uncertainty-mapper) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_duplicate | s1 | Turn 5: a stake measured twice in one export is flagged. | s1.duplicate |
| R_geojson_lonlat | s10 | Turn 3: a GeoJSON that opens in QGIS on the right spot: RFC 7946 longitude/latitude, not UTM metres. | s10.geojson |
| R_rerun | s10 | Turn 5: one command regenerates everything, bit for bit the same. | s10.rerun |

Specs per session: s1 3, s2 2, s3 3, s4 3, s5 3, s6 2, s7 2, s8 2, s9 3, s10 3
