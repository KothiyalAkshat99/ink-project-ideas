# metervee assets: NEM12/NEM13 meter data files for one retailer's commercial sites

`gen/build_all.py` (stdlib only, deterministic) generates everything. No real meter data is used: the file layout
follows the Australian market operator's public "Meter Data File Format Specification NEM12 & NEM13" (100/200/300/400/
500/900 and 250/550 records, quality flags A/S/E/N/V, 30- and 5-minute interval lengths, market time AEST with no
daylight saving). Retailer, metering data providers (MDPNORTH, MDPSOUTH, MDPWEST), customers and NMIs are fictional.
Load shapes are synthetic per site class with noise; faults are injected; truth is computed by the rules in
`samples/notes/`, written as Jordan's own notes.

Regenerate: `python3 -I gen/build_all.py` (seconds); `--bulk` adds `samples/bulk/` (about 2 minutes, 120 MB, not
committed; MANIFEST.json holds the sha256 of every bulk file and the command).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/nem12/MDPNORTH_NEM12_20250120_20250331.csv`, `samples/master/sites.csv` | 12 commercial NMIs, 10 weeks of 30-min data: gaps (N), a missing day, a zero run, a spike, substituted (S14) intervals, register reads (one register 5 % ahead) | s1-s3, s5, s6, s8, s10 | generated | own (CC0) | 280 KB | main() |
| `samples/profiles/class_profiles.csv` | class load profiles (weekday/Saturday/Sunday) | s3 | generated | CC0 | 6 KB | class_shape() |
| `samples/notes/validation_rules.txt`, `samples/notes/estimation_rules.txt` | Jordan's rules | s2, s3 | generated | CC0 | 2 KB | VAL_NOTE, EST_NOTE |
| `samples/nem12/MDPSOUTH_NEM12_20250928_20251012.csv`, `samples/notes/MDPSOUTH_dst_email.txt` | local-time timestamps across the 5 Oct 2025 DST change (46-interval day) | s4 | generated | CC0 | 10 KB | build_dst() |
| `samples/config/customer_overrides.txt` | two customers' contractual estimation rules | s6 | generated | CC0 | <1 KB | OVERRIDES |
| `samples/nem13/MDPWEST_NEM13_2025Q1.csv` | accumulation reads (250/550), one register rollover, one zero | s7 | generated | CC0 | <1 KB | build_nem13_5min() |
| `samples/nem12/MDPNORTH_NEM12_5MIN_20250301_20250314.csv` | 5-minute NEM12 (288 intervals a day) with a spike | s7 | generated | CC0 | 74 KB | build_nem13_5min() |
| `samples/notes/dispute_D-2025-117.txt` | reviewer's finding against the class-profile estimate | s8 | generated | CC0 | <1 KB | DISPUTE |
| `samples/bulk/MDPNORTH_NEM12_YYYYMM.csv.gz` (36 files, not committed) | 1,000 NMIs × 3 years of 30-min data (52.6 M intervals), one zero run and two spikes | s9 | generated | CC0 | 120 MB | build_bulk() |
| `samples/nem12/MDPNORTH_NEM12_LATE_20250410.csv` | late actuals for the five estimated gaps | s10 | generated | CC0 | 2 KB | main() |
| `check_inputs/broken_nem12.csv` | truncated, malformed NEM12; never staged | s1 | generated | CC0 | <1 KB | main() |
| `truth/metervee.json` | day totals, validation results, estimates per method, DST-repaired totals, NEM13 quantities, accuracy per method, bulk probes | all | generator | — | 6 KB | main() |

Totals: 0.4 MB committed; 120 MB generated on demand for s9.
