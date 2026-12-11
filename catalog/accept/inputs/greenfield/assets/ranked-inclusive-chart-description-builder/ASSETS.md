# chartsay assets — Gethin's desk/ folder

Written 2026-12-11 (Phase 2 enrichment). Real data: five ONS Labour Force Survey time series, downloaded once on
2026-12-11 from the ONS time-series CSV generator and committed unchanged in `gen/raw/`. Everything else is generated
by seeded stdlib Python. The outlet, the reader and the reporters are fictional.

**Real data attribution:** Source: Office for National Statistics licensed under the Open Government Licence v.3.0
(https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Release date in the files: 17-11-2026.

| Raw file (`gen/raw/`) | Series | URL | sha256 |
|---|---|---|---|
| `ons_ycnm_lms.csv` | LFS: ILO unemployment rate: Wales: All: %: SA (YCNM) | https://www.ons.gov.uk/generator?format=csv&uri=/employmentandlabourmarket/peoplenotinwork/unemployment/timeseries/ycnm/lms | bc22af9c467691cdf27f52bebe887a57187fedd6c12fb7f94f537c4a3e0111f5 |
| `ons_ycnl_lms.csv` | … England (YCNL) | …/timeseries/ycnl/lms | 7a804866a45227f796f47bf91d0a90c6f48da64ca0aeebb12844bb7b7c52d20c |
| `ons_ycnn_lms.csv` | … Scotland (YCNN) | …/timeseries/ycnn/lms | d68eec4bf5509a48edd3e74eed243e17add1be8248c030783bb3b26f36c66fcd |
| `ons_zsfb_lms.csv` | … Northern Ireland (ZSFB) | …/timeseries/zsfb/lms | 971734200a45196720f04e7a4651afa624ed74d341d4f93bd8291cdb0686f5cd |
| `ons_mgsx_lms.csv` | Unemployment rate (aged 16 and over, seasonally adjusted), UK (MGSX) | …/timeseries/mgsx/lms | d058f9cc72b74205ecce678e8e4fda0db6dfbcc7dcffba86681e672a8c71332a |

Regenerate (from this folder, stdlib only, no network):
```
python3 -I gen/build.py --out .      # samples/desk (except archive2026), check_inputs/, truth/checks.json, truth/facts.json
python3 -I gen/archive.py --out .    # samples/desk/archive2026/, truth/archive.json
```

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/desk/charts/unemployment-wales-monthly.vl.json` | line chart, rolling three-month periods, `usermeta` (unit, period convention, Welsh title) | s1–s7 | build.py | CC0 | 1 KB | hand-specified |
| `samples/desk/charts/unemployment-nations-2025.vl.json`, `uk-unemployment-annual.vl.json` | bar charts with a `filter` transform (5 bars / 7 bars from one 35-row CSV) | s1, s2, s8 | build.py | CC0 | 1 KB | |
| `samples/desk/charts/unemployment-nations-quarterly.vl.json` | 5-series line chart, legend domain UK, England, Wales, Scotland, Northern Ireland | s1, s9 | build.py | CC0 | 1 KB | |
| `samples/desk/charts/rail-strike-cancellations.vl.json` | bar chart with gap markers in `usermeta` | s3, s8 | build.py | CC0 | 1 KB | |
| `samples/desk/data/ons/ycnm-lms.csv` | the raw ONS download as it comes (metadata lines; 34 annual, 138 quarterly, 413 monthly rows) | s1 | ONS YCNM | OGL v3.0 | 10 KB | copy of gen/raw/ons_ycnm_lms.csv |
| `samples/desk/data/wales_unemployment_monthly.csv` | tidy 2023 JAN–2026 AUG (44 rows; ONS middle-month labels as `period`) | s1–s7 | ONS YCNM | OGL v3.0 | 1 KB | reshaped |
| `samples/desk/data/unemployment_nations_annual.csv` | 2019–2025, five areas (35 rows) | s1, s2, s8 | ONS MGSX/YCNL/YCNM/YCNN/ZSFB | OGL v3.0 | 1 KB | reshaped |
| `samples/desk/data/unemployment_nations_quarterly.csv` | 2019 Q1–2026 Q3, five areas (155 rows) | s1, s9 | same | OGL v3.0 | 5 KB | reshaped |
| `samples/desk/data/rail_strike_cancellations.csv` | 2024–2025 monthly services cancelled; real zeros, `[x]` and blank gaps with notes | s3, s8 | generated | CC0 | <1 KB | hand-specified values |
| `samples/desk/data/revised/wales_unemployment_monthly.csv` | the "December re-download": 2026 JUN 4.3→4.2, JUL 3.4→3.5, new 2026 SEP 3.9 | s5 | ONS values + generated revision | OGL v3.0 (base) / CC0 (changes) | 1 KB | build.py |
| `samples/desk/notes/style-notes.md` | the desk's description rules (middle-month periods, percentage points, gaps, Welsh mutations) | s1–s10 | own text | CC0 | 2 KB | |
| `samples/desk/notes/question-*.txt` (3) | reporters' question notes | s2, s3 | own text | CC0 | <1 KB | |
| `samples/desk/notes/reader-complaint-2026-10.txt`, `revision-note-2026-12.txt`, `long-description-request.txt`, `desk-guide-outline.md` | context for s4, s5, s9, s10 | s4, s5, s9, s10 | own text | CC0 | 2 KB | |
| `samples/desk/alt/en/alt_01..10.txt` | reporters' alt texts: 4 right (01, 07, 08 with a vague clause, 10), 6 with one planted error each | s4 | own text | CC0 | 2 KB | |
| `samples/desk/alt/pairs/pair_01..06.{en,cy}.txt` | English/Welsh pairs: 01, 05, 06 consistent (mutated months), 02 number, 03 period, 04 direction | s6 | own translations | CC0 | 2 KB | |
| `samples/desk/terms/termau.csv` | the desk's English–Welsh term list (radical month forms, units, directions, places) | s6 | own | CC0 | 1 KB | |
| `samples/desk/descriptions/published/index.csv` + `p01..p08_*.txt` | descriptions published in Nov 2026 (and two older ones for other charts) | s5 | own text | CC0 | 2 KB | |
| `samples/desk/descriptions/status.csv` + `drafts/*.{en,cy}.txt` (10) | approval state: wales monthly + UK annual fully approved; nations 2025 cy draft; quarterly drafts; rail approved but its cy text names June | s7, s8 | own text | CC0 | 3 KB | |
| `samples/desk/archive2026/` (index.csv, 600 × charts/*.vl.json, data/*.csv, alt/*.en.txt) | the 2026 archive for the CI step: 37 charts with one planted wrong claim (10 peak period, 9 latest value, 9 direction, 9 not-lowest), 56 with a vague closing sentence | s10 | generated (seed 6006); values are not real statistics, places are labels only | CC0 | 0.77 MB | archive.py |
| `check_inputs/bad-field.vl.json` | the Wales spec with y field `rate_pc` | s1 check | build.py | CC0 | 1 KB | |
| `check_inputs/wales_unemployment_monthly_shuffled.csv` | the 44 rows in a seeded random order | s2 check | build.py | OGL v3.0 | 1 KB | |
| `check_inputs/alt_hidden_01.txt`, `alt_hidden_02.txt` | a right "lowest" sentence; "rose" between two 3.4% periods | s4 checks | own | CC0 | <1 KB | |
| `check_inputs/cy_hidden_01.txt`, `cy_hidden_02.txt` | Welsh sentences checked alone: right (o Fehefin i Awst 2026, 3.4), wrong lowest period | s6 checks | own | CC0 | <1 KB | |
| `check_inputs/desc_special.en.txt` | description with `<`, `&` and quotes | s7 check | own | CC0 | <1 KB | |
| `truth/checks.json` | flat per-spec truth (counts, extremes, periods, alt/pair verdicts, stale ids, package lists, quarterly series facts) | s1–s9 | build.py | — | 6 KB | computed from the data |
| `truth/facts.json` | full facts per chart + the raw ONS file layout | reference | build.py | — | 4 KB | computed |
| `truth/archive.json` | flagged chart ids with the error kind, counts, vague-only ids | s10 | archive.py | — | 4 KB | recorded while planting |

**Check-time inputs** (`check_inputs/`) are never staged in the project: no session lists them as fixtures; only the
hidden-check stage copies them when a spec names them.

**Placement:** `samples/desk/` → `desk/` in the project (gitignored). Everything can go in before s1.

**Verification (2026-12-11):** two regenerations into scratch folders match `MANIFEST.json` byte for byte. Every
alt-text, pair, stale and package verdict was checked against the CSV values by hand; the archive verdicts were
re-derived by an independent parser of the alt texts (0 mismatches over 600 charts).

**ONS period convention used by the truth:** the monthly rows of an ONS LFS time-series download are rolling
three-month averages labelled by the middle month (2026 AUG = July to September 2026; it equals the 2026 Q3 value in
the same file). Quarterly rows are calendar quarters.
