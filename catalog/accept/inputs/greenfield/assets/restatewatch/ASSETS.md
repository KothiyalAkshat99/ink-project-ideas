# restatewatch assets — Tolu's SEC fundamentals history

**Real data.** `samples/fsds/2015q1.zip` … `2024q4.zip` are cut from the SEC's Financial Statement Data Sets
(https://www.sec.gov/files/dera/data/financial-statement-data-sets/<quarter>.zip, downloaded 2026-12-12; US government
work, public domain). `gen/source_zips_sha256.txt` lists the 40 source zips (3.6 GB, not committed) with sha256 and size.
`gen/fetch_filter.py` made the extracts once from them; rerunning it on the same downloads gives byte-identical zips
(checked 2026-12-12). The rows carry real company names and business addresses and phone numbers as filed with the
SEC (public filer data, not people's data); no individuals.

Selection (fetch_filter.py): companies with a 10-K or 10-Q in at least 39 of the 40 quarters and filer status large
accelerated; the 40 with most 10-K/A and 10-Q/A filings plus 80 more drawn with seed 41 (120 companies). Per quarter:
their 10-K, 10-Q, 10-K/A and 10-Q/A submissions; num.txt rows for 43 common concepts with no segment and no
co-registrant; tag.txt and pre.txt rows to match; the SEC readme. Current layout (num.txt with `segments`).

Regenerate the derived files and truth (stdlib, deterministic, ~5 s):
```
python3 -I gen/build_all.py
```
The generator is the reference engine: fact key (CIK, tag, period end, quarters, unit), lineage ordered by filed date then
accession, a change whenever the value differs from the filing before, "rounding only" when the value with more
trailing zeros (precision capped at millions, at least thousands) equals the other rounded to it, EPS tolerance 0.005.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/fsds/<quarter>.zip` ×40 | the quarters as Tolu keeps them | s1–s3, s9 | SEC FSDS (real) | public domain | 6.5 MB | fetch_filter.py (once) |
| `samples/archive/2016q2_downloaded_2017-02.zip` | 2016q2 in the pre-2024 num.txt layout (`coreg` before `ddate`, no `segments`), re-cut from the current SEC file | s4 | SEC FSDS (real) | public domain | 0.1 MB | build_all.py |
| `samples/models/value_screen.yaml`, `quality_factor.yaml` | facts each model reads, last run | s5, s10 | picked from the data | CC0 | 1 KB | build_all.py |
| `samples/notes/reviewer_false_alerts_2025-03.md` | three real rounding-only changes | s6 | from the data | CC0 | 1 KB | build_all.py |
| `samples/notes/*.txt`, `query_requests_2025-07.md` | trigger, layout note, dump note, query requests, other teams | s1, s4, s7, s8, s10 | written | CC0 | 3 KB | build_all.py |
| `check_inputs/broken_quarter.zip`, `config_with_dump.toml` | damaged quarter (hunt); old config with the dump option (s7); never staged | hunts, s7 | written | CC0 | 1 KB | build_all.py |
| `truth/restatewatch.json` | lookups, lineage, change and class counts, model alerts, ten-year counts | all | computed | CC0 | 10 KB | build_all.py |
