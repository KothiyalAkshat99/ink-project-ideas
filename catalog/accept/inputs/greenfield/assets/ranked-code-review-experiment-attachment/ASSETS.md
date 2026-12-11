# pincheck assets (card ranked-code-review-experiment-attachment) — Hamid's review/, review-checks/ and archive/ folders

Everything is generated (own work, CC0) by `gen/build_all.py` (Python stdlib + git; node is used to run every check
on every series version so the pass/fail truth is measured, not assumed). The reviewed code (`gen/srcfiles.py`) is
an original small routing core in ESM JavaScript; the people, company and domain (`fenlane.example`) are fictional and
the staging token is a made-up string. Patch series are made with real `git format-patch` from scripted commits with
fixed author and committer dates, so they are byte-identical on every run.

Regenerate (from this folder): `python3 -I gen/build_all.py` (about 3 s; needs git and node on PATH).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/review/routeplanner-base.bundle` | the reviewed repo at its base commit (clone it; HEAD = main) | s1+ | generated | CC0 | 2 KB | git bundle |
| `samples/review/series-v1/` | 4 patches: merge duplicate stops, name the service term, return to depot when full, tests | s1, s2 | generated | CC0 | 12 KB | git format-patch |
| `samples/review/series-v2/` | strict-mode guard inserted 3 lines above the pinned line | s3, s6 | generated | CC0 | 12 KB | git format-patch |
| `samples/review/series-v2.1/` | capacity loop copied into `capacityLegsByWeight` (ambiguous anchor) | s4 | generated | CC0 | 13 KB | git format-patch |
| `samples/review/series-v3/` | service term changed (stale), `capacityLegs` moved below `planRoute`, empty list fixed | s5, s6, s9, s10 | generated | CC0 | 12 KB | git format-patch |
| `samples/review-checks/{empty-stops,service-time,capacity-split}.*`, `fixtures/`, `expected/` | Hamid's checks | s1+ | generated | CC0 | 4 KB | build_all |
| `samples/review-checks/staging-call.*`, `fixtures/staging-call.json` | check whose fixture carries the staging API token | s7 | generated | CC0 | 1 KB | build_all |
| `samples/archive/2026-08-zones/` | archived review; `review-checks/fixtures/zones.json` deliberately absent | s8 | generated | CC0 | 3 KB | build_all |
| `samples/review-checks/pins30.csv` | 30 pins on non-trivial v1 hunk lines | s9 | seed 909 | CC0 | 2 KB | build_all |
| `truth/pincheck.json` | anchors per version, check outcomes per version (measured with node), s1/s4/s7/s8/s9 facts | s1–s10 | generator | — | 20 KB | build_all |

Totals: committed ≈ 0.2 MB; nothing uncommitted.

Truth notes: the anchor rule is the one stated in the s3 ask: the trimmed target line with the two trimmed lines
above and below (empty beyond the file ends) must match a window of the new file exactly; one match = unchanged (same
line) or moved, none = stale, several = ambiguous. Line numbers are 1-based in the new file of the patch. Outcomes:
empty-stops fails on v1, v2 and v2.1 (TypeError, exit 1) and passes on v3; service-time (1513), capacity-split and
staging-call pass everywhere. The s9 queue is every pin not `unchanged` between v1 and v3.
