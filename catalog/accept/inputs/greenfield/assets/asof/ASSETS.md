# asof assets: a São Paulo bank's transaction extract, raw bitemporal log, labels, partner files and Beatriz's notes

`gen/build_all.py` generates everything (stdlib only, deterministic):
- `python3 -I gen/build_all.py` writes the committed set in about 45 s;
- `--big` also writes the year in about 9 minutes.

The truth comes from `gen/asofref.py`, a reference implementation of the rules in the notes: windows, versions known
at as_of, the São Paulo local day with 2018–19 summer time, label maturity and policies, the restated table and
lineage. Each customer has an own random stream, so the year's truth for 25 sampled customers is computed without
writing the year.

During carding an independent script re-derived the truth from the shipped CSV and fixed-width files, without
using the reference. It covered the points of s1, s3, s4 and s6, the restated sample, the training counts and the
lineage, and found 0 mismatches.

Nothing comes from outside. The bank, the partner acquirer, customers, merchants and Pix keys are fictional.
Pix keys are random EVP-style ids.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/extract/transactions_2019-02-03.csv` | 53,892 transactions Feb–Mar 2019 (final versions as the warehouse stood on 2 Apr; no known_at) | s1- | generated | CC0 | 3.7 MB | main() |
| `samples/points/review_queue_march.csv`, `samples/notes/features_v1.txt` | 200 March points; v1 feature definitions | s1 | generated | CC0 | 9 KB | main(), NOTE_FEATURES |
| `samples/labels/labels_2019.csv`, `samples/notes/training_sets.txt` | chargeback and MED reports (256 rows incl. withdrawals in v2); training-set rules and the snapshot ask | s2- | generated | CC0 | 12 KB | main(), NOTE_TRAINING |
| `samples/log/known_date=2019-02-01 … 2019-04-07/part-0.csv` | 66 partitions, 60,764 versions (3 % arrive 1–10 days late, 1 % hours late, 1.2 % corrected later) | s3- | generated | CC0 | 5.8 MB | Cust.day() |
| `samples/points/review_queue_feb_mar.csv`, `samples/notes/validation_finding.txt` | 240 points: 80 where the extract leaks, 120 just after local midnights in summer time or at the summer-time end | s3 | generated | CC0 | 11 KB | main(), NOTE_LEAK |
| `samples/points/pix_payments_march.csv`, `samples/notes/pix_features.txt` | 150 Pix points with payee keys (60 % known payees) | s4 | generated | CC0 | 10 KB | main(), NOTE_PIX |
| `samples/year/log/known_date=…/part-0.csv`, `samples/year/labels/labels_year.csv`, `samples/points/weekly_2018_2019.csv` | Jul 2018 – Jun 2019, 40,000 customers; 52 Mondays × 40,000 points | s5 | generated, **not committed** | CC0 | see MANIFEST | write_year() (`--big`) |
| `samples/notes/the_year.txt` | the year ask, 512 MB | s5 | generated | CC0 | 1 KB | NOTE_YEAR |
| `samples/partner/acq_20190216.txt`, `samples/partner/acq_20190217.txt`, `samples/points/partner_review.csv`, `samples/notes/partner_files.txt` | 240 fixed-width rows with local wall times around the repeated 23:00 hour; 119 points | s6 | generated | CC0 | 30 KB | main(), NOTE_PARTNER |
| `samples/notes/restated_table.txt` | restated daily table and incremental update | s7 | generated | CC0 | 1 KB | NOTE_RESTATED |
| `samples/notes/snapshots_decision.txt` | the removal decision | s8 | generated | CC0 | 1 KB | NOTE_SNAP_REMOVAL |
| `samples/notes/lineage.txt` | lineage format | s9 | generated | CC0 | 1 KB | NOTE_LINEAGE |
| `samples/labels/labels_2019_v2.csv`, `samples/notes/med2.txt` | labels with med_withdrawn; policy v2 | s10 | generated | CC0 | 12 KB | main(), NOTE_MED2 |
| `check_inputs/bad_log/…`, `check_inputs/bad_points.csv` | broken amount, short row, duplicate version, bad timestamp; never staged | hunts | generated | CC0 | <1 KB | main() |
| `truth/asof.json` | feature values for every points file, training counts and samples, restated sample and recompute bounds, lineage, year sample | all | generator | — | see MANIFEST | main() |

The committed set is about 10 MB (largest file 3.8 MB). The year is listed in MANIFEST.json with `committed:false` and is ignored by
`.gitignore`.
