# bandwidth assets: a Solukhumbu community ISP's flow captures, subscribers and billing notes

`gen/build_all.py` (Python 3.10+; numpy only for the month capture) builds everything. To regenerate:

- `python3 -I gen/build_all.py` builds the captures for s1–s8 and s10, the data, the notes, the check inputs and
  every truth file, including the month's bills. It takes about 30 s.
- `python3 -I gen/build_all.py --month` also writes `samples/captures/shrawan_2082.bwcap` (1.03 GB, gitignored).
  It takes about 60 s.

Regeneration is byte-identical. MANIFEST.json holds every file's sha256 and the command that makes it.

**Real material.** The Bikram Sambat month lengths come from the nepali-datetime project, file
`nepali_datetime/data/calendar_bs.csv`:

- Source: https://raw.githubusercontent.com/amitgaru2/nepali-datetime/master/nepali_datetime/data/calendar_bs.csv,
  commit c668263100fa854531021b73d71b3a7180184971, fetched 2026-12-14.
- sha256 f8dcb109042c06f4e2c30a5051c2ff9166aad05ec81061a3b9b1a8c41b49bfa5.
- Licence: Apache License 2.0. The project's `license.txt` is kept in `gen/bs/license.txt` (sha256
  3069364277cbf30e78284391394e6d2e39c89336bfa7ccc48b2073eedf8bc8f8).
- The full file is in `gen/bs/`. The years 2080–2085 are copied unchanged into
  `samples/data/bs_months_2080_2085.csv`, with English month names added as the header.
- The table is anchored at BS 1975-01-01 = 1918-04-13 (AD), the project's own anchor. The generator derives BS
  2082-01-01 = 2025-04-14, which matches the Nepali calendar.

**Generated / written for the card.** Routers, flows, captures, subscribers, accounts, bundles, prices and every note.
Khumbu Sajha Net, its board, Ang, the treasurer, the accountant and every subscriber and lodge are fictional. The
village names are real places on the trail, used only as site names. Subscriber names are common Sherpa, Rai, Tamang
and Gurung given names and surnames, combined at random. Lodge names are invented. Addresses are private
(10.0.0.0/8, 172.16.0.0/16) or well-known public service addresses used as remote ends.

**The reference.** The generator holds the notes in code:

- `decode_capture()` decodes a capture exactly as `notes/collector.md` and `notes/ipfix.md` describe: templates per
  (exporter, source id or observation domain), drop before template, end times, losses.
- `attribute()` applies `notes/billing.md`: own router only, local traffic free, and later the longest prefix.
- `daily()` and `bills()` apply `notes/bs_billing.md`.

Every truth file comes from decoding the written capture, not from the generated flows. The month capture repeats
one base day 31 times with receive times, sysUptime, unix_secs, sequence and switched times shifted, so its truth is
31× the base day. After writing, the generator decodes the first two days and the last day to confirm this.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/captures/namche_2025-07-20.bwcap` | 3 routers, 20:00–08:00 Nepal time; Syangboche starts without its template | s1, s2, s6 | generated | CC0 | 0.14 MB | build_v9_capture() |
| `samples/captures/khumbu_2025-07-22.bwcap`, `..._shuffled.bwcap` | 40 village routers + Lukla core for one Nepal day, two firmware layouts on template 256, Kyangjuma reboot, Pheriche uptime wrap, 5 lost datagrams; the twin has the routers interleaved in another order | s3, s5, s6, s8 | generated | CC0 | 2 × 1.5 MB | build_v9_capture() |
| `samples/captures/namche_shrawan_2082.bwcap` | 3 routers from 30 Ashar to 2 Bhadra 2082 with flows at the month boundary ±1 ms and at 23:00, three heavy users | s4, s7, s8, s10 | generated | CC0 | 1.6 MB | build_v9_capture() |
| `samples/captures/khumbu_2025-08-20_ipfix.bwcap` | 12 IPFIX routers (enterprise field, variable length up to 313 bytes, options) + 28 v9 routers | s6 | generated | CC0 | 1.4 MB | ipfix_stream() |
| `samples/captures/shrawan_2082.bwcap` (not committed) | all of Shrawan 2082, 40 routers, 18.7 M records | s9, s10 | generated | CC0 | 1.03 GB | month_build() with `--month` |
| `samples/data/bs_months_2080_2085.csv` | BS month lengths | s4– | nepali-datetime | Apache-2.0 | 1 KB | copied from gen/bs |
| `samples/data/sites.csv`, `subscribers.csv`, `bundles.csv` | 40 sites, 600 subscribers, 3 bundles | s1– | generated | CC0 | 35 KB | main() |
| `samples/data/accounts.csv` | 585 accounts: 5 lodge ranges (one /30 inside a /29) + the other subscribers as /32 | s8– | generated | CC0 | 34 KB | main() |
| `samples/notes/collector.md`, `billing.md`, `bs_billing.md`, `namche_2082-05-02.txt`, `ipfix.md`, `board_2082-06-01.txt`, `lodge_accounts.md`, `accounting_export.md` | Pemba's notes, Ang's note, the board minutes | s1–s10 | written for the card | CC0 | 7 KB | constants |
| `check_inputs/bad/truncated.bwcap`, `garbage.bwcap` | robustness hunts (never staged) | s1 | generated | CC0 | 45 KB | main() |
| `truth/ip_totals_namche.csv`, `daily_*.csv`, `lost_*.csv` | per-address totals, daily usage, losses | s1–s3, s5, s6, s8 | reference | CC0 | 0.1 MB | decode_capture(), daily() |
| `truth/bs_months.csv`, `bills_*.csv` | BS month ranges, bills (with and without rollover, Ashar, Bhadra, accounts, the month) | s4, s7–s9 | reference | CC0 | 0.2 MB | bills() |
| `truth/export_2082-04.csv`, `export_month_2082-04.csv` | the accountant's import files | s10 | reference | CC0 | 50 KB | export_csv() |
| `truth/bandwidth.json` | facts quoted by the specs (counts, losses, totals) | all | reference | CC0 | 3 KB | main() |
| `gen/bs/calendar_bs.csv`, `gen/bs/license.txt` | the source table and its licence | — | nepali-datetime | Apache-2.0 | 17 KB | fetched once |
