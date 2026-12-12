# adtrack assets — Ifeoma's records folder

`gen/build_all.py` (stdlib only, deterministic, about 15 s) writes every file under `samples/`, `check_inputs/` and
`truth/adtrack.json`. Truth comes from the reference calculation in the same file (class `Ref`: values as of a date from
logs and installation history, applicability, next due, 90-day projection, evidence rule, migration discrepancies).
Regenerate: `python3 -I gen/build_all.py`.

## Real source

Nine FAA airworthiness directives (Federal Register final rules, public domain, 17 U.S.C. 105), fetched once on
2026-12-12 through the Federal Register API (`https://www.federalregister.gov/api/v1/documents.json`, search by model /
engine / propeller, then each document's `raw_text_url`):

| AD | FR document | Subject |
|---|---|---|
| 2004-08-17 | 04-9115 | 208B wing strut attach nuts |
| 2004-17-01 | 04-18554 | flap bellcranks (supersedes 2002-22-17, 2003-21-04) |
| 2006-01-11R1 | 06-2546 | ground icing: assist handle, AFM |
| 2007-10-15 | E7-9398 | known icing AFM supplement (supersedes 2006-06-06) |
| 2008-13-06 | E8-13564 | wing wire bundles |
| 2009-10-14 | E9-11518 | Hartzell counterweight slug bolts lot 224 |
| 2009-15-05 | E9-16465 | bridle cable tension |
| 2014-17-08 | 2014-20453 | PT6A-114/-114A CT blades |
| 2014-17-08R1 | 2015-10075 | PT6A-114/-114A CT blades, revised |

`gen/src/fr/AD_*.txt` (copied to `samples/records/faa/`) are extracts: the amendatory text from "Sec. 39.13 [Amended]"
up to the alternative-methods paragraph; FAA staff contact details are omitted. sha256 of the raw downloads
(`FR_<doc>.txt`, before extraction):
```
7cf4352b390d840492a580122db7242cdf9fae9a63f969f93c3edf51f23ee9de  FR_04-18554.txt
8337c2ecfcbd18b3b23ab02e707681b87947a591d5698b709a441664cc0565b6  FR_04-9115.txt
63b03ae9e1897ee7110fd1a9026ee617941c5a2f81594d4d1ba09a9a6bb2a282  FR_06-2546.txt
a022a45014da1994efdcb6fd372d354cd15d60bad5878d418f9021438c0617e8  FR_2014-20453.txt
2b156d9a36c4a60d99a7ca2bd1acd78d726746dfec38d82c1182c25211b69317  FR_2015-10075.txt
8c8040cc61d1a20ae87b7d35b3bf7acab4d0b90d51f0d1b47df13ea7f3cce8b2  FR_E7-9398.txt
2706f2e69c7a6eae29a66e5c131ba2f8f0dfd8e9e990afae0b94801c83241924  FR_E8-13564.txt
471ab847ecb2911d9a7f2e5a25945ab5f09b9b709e109748c23e082741f6ae00  FR_E9-11518.txt
98e2a282e82039cd676db223634241417f1b39ed6db2f8f7dee112c294fb199f  FR_E9-16465.txt
```

sha256 of the committed extracts:
```
b8711f98a93f98f78dbb68898f25f8c131b5758acdeadca567a2a3db77ff0604  AD_2004-08-17.txt
1222d0a335e973d0bb0b622aee2d2d58139fd1f15fa13d5e494731f18d8e091f  AD_2004-17-01.txt
fd9d7c571173f188aa296b60be7539d87b4d15093a255a1e17014420d9d213a7  AD_2006-01-11R1.txt
6f1bde0edf40baf967f70e0ad8a5a1658e8734f94f79c75b7372ce93e56ab44b  AD_2007-10-15.txt
89d63644a6e7ea86ae90b0ceda5bc0090d699235b8d97e18711cf3e9235f96c2  AD_2008-13-06.txt
5bb574ec27deb1ce2a72223b4799ec859489b2e3c690d9a367795488613f2718  AD_2009-10-14.txt
27de0c08280763b41b853f2bbffd84c99ae1750c3ec418f2845dbf37bef70b77  AD_2009-15-05.txt
9bae7c1d497a6dfe1ae71fc7323df591e93f8bb6079d67079565f838e7156360  AD_2014-17-08.txt
b4ca73e2d3a011349549c73130466cd063f901d3cb0ec827a9500fcee0efa29b  AD_2014-17-08R1.txt
```

The YAML files in `samples/records/ads/` are the persona's transcriptions of these texts (written in `AD_DEFS`):
applicability, paragraphs, thresholds, repeat intervals, terminating actions, supersession and credit. They simplify
tables (e.g. 2007-10-15 is reduced to the 208B paragraphs) and are marked as transcriptions.

## Files

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/records/faa/AD_*.txt` | AD texts | s2–s10 | Federal Register | public domain | 88 KB | extract |
| `samples/records/ads/AD_*.yaml` | her AD transcriptions (R1 from s6) | s2, s6 | from the real ADs | public domain content | 40 KB | build_all.py |
| `samples/records/fleet/aircraft.csv`, `engines.csv`, `propellers.csv`, `components.csv`, `installs.csv` | fleet at 2012-01-01, installs to March 2015 | s1 | synthetic | CC0 | 4 KB | build_all.py |
| `samples/records/flight_logs/flight_log_2012-01.csv` … `2015-03.csv` | daily tech log pages; 3 pages entered twice | s1 | synthetic | CC0 | 300 KB | build_all.py |
| `samples/records/compliance/compliance.csv` | 79 records to 31 March; 6 remark-only; CV05 2009-15-05 missing; CV02 2004-08-17 date as in the old sheet | s3 | synthetic | CC0 | 10 KB | build_all.py |
| `samples/records/flight_logs/flight_log_2015-04.csv`, `fleet/installs_2015-04.csv`, `compliance/compliance_2015-04.csv`, `notes/engine_change_2015-04.txt` | engine change CV03 → CV07 | s5 | synthetic | CC0 | 12 KB | build_all.py |
| `samples/records/flight_logs/flight_log_2015-05.csv`, `-06.csv`, `fleet/installs_2015-05-06.csv`, `compliance/compliance_2015-05-06.csv` | May–June | s6 | synthetic | CC0 | 20 KB | build_all.py |
| `samples/records/fleet/*_added_2015-06.csv`, `compliance/transfer_CV11_CV12.csv`, `notes/acquisition_CV11_CV12.txt` | two aircraft from 10 June (CV12 propeller with lot 224 bolts) | s7 | synthetic | CC0 | 3 KB | build_all.py |
| `samples/records/notes/qm_compliance_evidence.txt` | the evidence rule | s8 | synthetic | CC0 | 1 KB | build_all.py |
| `samples/old_records/` | spreadsheet export (74 lines, 7 planted discrepancies), 114 work cards, records office note | s9 | synthetic | CC0 | 32 KB | build_all.py |
| `samples/records/notes/audit_layout.txt` | inspectors' package layout | s10 | synthetic | CC0 | 1 KB | build_all.py |
| `check_inputs/broken_log/` | a flight log with empty and written-out values; never staged | s1 | synthetic | CC0 | 1 KB | build_all.py |
| `truth/adtrack.json` | per-session truth | all | reference calculation | — | 96 KB | build_all.py |
