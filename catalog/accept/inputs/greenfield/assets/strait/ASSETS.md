# strait assets: a Tuzla maritime group's Bosphorus traffic studies

`gen/build_all.py` (Python 3.9+, standard library only; uses the system tz database for Europe/Istanbul) builds
everything. Regenerate: `python3 -I gen/build_all.py` (about 15 s, including a minute-stepped reference run of the
whole 2025 year). MANIFEST.json holds every file's sha256 and command.

**Real material.** IANA time zone database release 2025b (`tzdata2025b.tar.gz` from
https://data.iana.org/time-zones/releases/, sha256 11810413345fc7805017e27ea9fa4885fd74cd61b2911711ad038f5d28d71474),
file `europe`: the EU rules, the 2015–2017 Turkey comments and the Europe/Istanbul zone, lines copied unchanged into
`gen/tz/tzdata2025b_europe_istanbul.txt` and `samples/notes/tz_istanbul_tzdata2025b.txt`. Public domain
(`gen/tz/LICENSE`). The NOAA solar calculator formulas in `notes/gun_isigi.md` are US Government work (public domain).

**Generated / written for the card.** Ships, names, arrival times, traffic rates, pools, closures and every note.
The section lengths (17.0 nm) follow the strait's real extent; the monthly current table is a schematic shaped like
the Bosphorus surface current (strongest off Kandilli, highest in late spring), not measured data. The faculty
group, Prof. Demir, Burak, Kaptan Nuri, the terminal operator and the cluster are fictional.

**The reference.** `simulate()` in the generator steps minute by minute through the rules in the notes (dispatch in
arrival order, no head-of-line blocking, starts in the same minute count for later candidates); every truth file
comes from it. Sunrise and sunset are asserted to lie at least 0.6 ms from a whole minute, and every transit time at
least 1e-4 minutes from one, so rounding is unambiguous.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/arrivals/gun_2025-03-12.csv` | one day, 126 ships | s1, s2, s7 | generated | CC0 | 10 KB | traffic() |
| `samples/arrivals/gunisigi_2015-2017.csv` | 337 ships (248 dangerous) in Oct–Nov 2015, Oct–Nov 2016 and the 2016/17 year end | s3 | generated | CC0 | 27 KB | traffic() |
| `samples/arrivals/ocak_2025.csv` | January 2025, 3,469 ships | s4, s5, s9, s10 | generated | CC0 | 0.26 MB | traffic() |
| `samples/arrivals/vts_2025-01_v2.csv` | the same January in VTS v2 (UTC, dm, IMDG, 355 ships with class 2.2 or 9, 76 of 199.x m) | s10 | generated | CC0 | 0.26 MB | arrivals_v2() |
| `samples/arrivals/yil_2025.csv` | 2025, 41,830 ships | s8 | generated | CC0 | 3.1 MB | traffic() |
| `samples/data/bogaz_kesimleri.csv`, `akinti_aylik.csv` | sections and the monthly current table | s1– | written for the card | CC0 | 1 KB | SECTIONS, CURRENT |
| `samples/data/trafik_oranlari.csv` | ships per day and dangerous share by month | s4 | written for the card | CC0 | 1 KB | RATES |
| `samples/data/kapanislar_2025-01.csv` | three January closures | s9 | written for the card | CC0 | 1 KB | main() |
| `samples/senaryolar/*.ini` | temel, kilavuzlu, kilavuzlu_yolcu (passenger priority), gunisigi, temel_kilavuzlu, esik150 | s1–s9 | written for the card | CC0 | 2 KB | ini() |
| `samples/notes/kurallar.md`, `kilavuz_romorkor.md`, `toplanti_2025-04-02.md`, `gun_isigi.md`, `senaryo_karsilastirma.md`, `hpc_kesinti_2025-07-14.txt`, `kaptan_nuri_2025-09-09.txt`, `kapanislar.md`, `vts_v2_format.md` | Elif's notes and mails | s1–s10 | written for the card | CC0 | 15 KB | constants |
| `samples/notes/tz_istanbul_tzdata2025b.txt` | tz rules excerpt | s3 | IANA tz | public domain | 3 KB | copied |
| `check_inputs/bad/bad_entrance.csv`, `slow_ship.csv` | robustness hunts (never staged) | s1 | generated | CC0 | 1 KB | main() |
| `truth/ships_*.csv` | per-ship start, exit, wait (day, day with pools, with priority, daylight set, January, January with closures) | s1–s3, s9, s10 | reference | CC0 | 0.45 MB | simulate() |
| `truth/summary_*.csv` | group summaries (day, January ×3, 2025) | s1, s2, s4, s5, s8, s9 | reference | CC0 | 4 KB | summary() |
| `truth/daylight_windows.csv`, `year_end_gunisigi.csv` | H9 | s3 | reference | CC0 | 1 KB | window(), year_end() |
| `truth/strait.json` | facts quoted by the specs (counts, generator tolerance, the H18 bound) | all | reference | CC0 | 4 KB | main() |
| `gen/tz/*` | tzdata excerpt and licence | — | IANA tz | public domain | 3 KB | fetched once |
