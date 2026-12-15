# tslog — a crash-consistent time-series store for SD-card river loggers in the Apuseni, with a host CLI: retention ring, seek by time, per-channel CSV, fsck after brown-outs, legacy cards migrated, hydrological days, 2 GB cards in 64 MB, a bounded power-up check (C, CMake, no web)

**Status:** next50 card #31 (written 2026-12-14 from NEXT50_PROPOSAL_v2.md #31 and audit_next50/rows_27_38.md: the
"logfs" row narrowed to a time-series logger store) · **Domain:** embedded storage (log-structured records on SD
cards) and field hydrology · **Depth:** 5/5 · **Platform:** a C11 library (no allocation in the core path, so it can go
back into the logger firmware) and a host CLI over card image files; no network, no HTTP, no browser ·
**Hard milestones:** H4@s3, H6@s5, H18@s7, H17@s9

**Persona:** Mihai Dragomir, 67, he, Cluj-Napoca. Mihai spent 31 years as a kernel developer, most of them on block
drivers and filesystems for a Cluj storage company (fictional), and retired in 2023. Since then he volunteers for
Asociația Apele Apusenilor (fictional: about twenty people who run a dozen river, spring and cave stations in the
Apuseni mountains, from Arieșeni to Răchițele, and share the series with a university hydrology group). He designed
the loggers' v3 card format and wrote their firmware; volunteers swap the SD cards every twelve days or so and bring
image files back to Cluj. He knows CRCs, write ordering, torn sectors and what an SD card's controller does after a
power loss better than almost anyone; his weak spots are the ones of someone who wrote the firmware himself: he
assumes the cards look the way his code wrote them, he reads time series on a desktop with plenty of RAM, and he
still thinks of the old v2 text cards as "just another reader".

**Why this tool:** the association's PC tools are a pile of Python scripts that read whole cards into memory, stop at
the first bad block and know nothing about the v2 folders, DST or the partners' day convention. After a hard January
(brown-outs at -24 °C left torn blocks on three cards and one card unreadable) he wants one C library that the
firmware and the PC share, with a CLI that reads, repairs and exports cards, and he wants crash consistency proved,
not hoped for: the tool tears its own writes at any block he names, and every case must repair to exactly what was
committed.

**Why not littlefs:** he looked at it. littlefs (BSD-3) is a fine power-loss-safe filesystem and littlefs-fuse would
let him mount a card on the PC, but it solves a different problem: its wear-levelling and copy-on-write metadata
duplicate what the SD card's own FTL already does, its files are byte streams, so time lookups, retention by age
and per-channel export would still be his code on top, and the hundreds of card images already in the archive are in
his own v3 format and the older v2 folders. NILFS2 and F2FS are host filesystems, not something a 64 KB MCU can run.
What he needs is narrower: an append-only ring of self-describing blocks, crash-consistent on media that tears
sectors, with a seek by time and a fsck that keeps every record whose block survives.

**Place, concretely:** Romania and the Apuseni shape the product in five ways. (1) The old v2 loggers kept Romanian
legal time (EET, UTC+2; EEST, UTC+3), with per-local-day files: the October hour happens twice and the March hour
never exists (and one logger switched 40 minutes late). (2) The partner hydrology group keeps hydrological days from
07:00 to 07:00 local time, like the old gauge readers' sheets, so days around the clock changes are 23 or 25 hours.
(3) Station names have the comma-below ș and ț, while the v2 files (ISO-8859-2) and an old config tool wrote the
cedilla forms ş and ţ, which partners' software treats as different stations. (4) Winter in the Apuseni (Arieșeni,
-24 °C) sags logger batteries until the SD write tears; cheap cards then hand back stale sectors. (5) The v2 files use
a decimal comma. Stations are real place names (Arieșeni, Gârda de Sus, Scărișoara, Vârtop, Băișoara, Mărișel, Albac,
Răchițele, Bistra, Lunca Arieșului, Beliș, Gilău); every association, person and reading is invented.

## Stack

**Language / toolchain:** C11 with GCC 13, CMake 3.28 and Ninja (all on jade), CTest. `libtslog` (block I/O behind
one interface: a file on the PC, the SD driver on the logger; superblocks, channel table, the ring, the seek, fsck,
the quick check, the legacy reader until s9, daily summaries, stitching) and the `tslog` CLI. zlib's CRC-32 is
written by hand (it is twenty lines); no libraries beyond libc.

| Package | Why (one line) | From |
|---|---|---|
| — | nothing: libc only | — |

**Kept hand-written (the measurable core):** the block layer and its counters, the tear hook, the ring writer and its
sync and ordering rules, fsck and the quick check, the seek by base_utc, the legacy parser with local time, the
daily summaries, the migration, the stitcher.

**Offline:** nothing is fetched; no package manager.

**Size:** a small library and one program; test cards are 0.1-4 MB; the check-time big cards are 2 GiB and a sparse
4 GiB (about 200 MB written).

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | GCC 13, CMake, Ninja on jade; libc only |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | everything generated by `gen/tsgen.py` (seeded, stdlib) with the reference model `gen/tsmodel.py`; the Romanian legal-time rule is the public EU rule (last Sundays of March and October, 01:00 UTC) |
| Testable objectively | PASS | Mihai fixes the card format, the CLI outputs, the fsck and quick-check reports, the legacy rules, the hydrological day and the migration report in his docs; the torn-write checks judge outcomes at every block write k |
| Size | PASS | committed ≈ 19.6 MB; the two big check images are not committed (MANIFEST.json: sha256 + command); staging ≤ 3.5 MB per session |
| jade | PASS | gcc 13, cmake 3.28, ninja present; the big checks need 2.3 GB of disk for the images and a sparse-aware `cp`; peak RSS checked at 64 MB |

## Assets

**Where the persona keeps it:** one folder next to the code: `docs/` (his specs), `cards/` (v3 card images from the
field), `channels/apuseni.chan`, `import/`, and from their sessions `legacy/`, `torn/`, `field/`, `cards-4k/`,
`history/` and `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/FORMAT.md`, `docs/CLI.md`, `docs/STATIONS.md` | the v3 card format, the CLI and its exact output, station names (comma-below rule) | s1 |
| `cards/{arieseni-2026-02,albac-2026-01,marisel-2026-04}.img` | three v3 cards: 1 MB never wrapped; 512 KB wrapped; a name written with a cedilla, across the March change | s1 |
| `channels/apuseni.chan`, `import/rachitele-2026-04-01.csv` | the standard channel list; two days of records to append | s1 |
| `docs/LEGACY.md`, `docs/RANGES.md`, `legacy/{scarisoara-2025-11,rachitele-2026-04}/`, `notes/legacy-cards.txt` | v2 folders (local time, decimal comma, ISO-8859-2), ranges and `--stats`, two old cards | s2 |
| `docs/FSCK.md`, `torn/arieseni-2026-01-17.img`, `notes/iarna-2026.txt` | fsck report, syncs and the tear hook; a card torn by a brown-out; the winter | s3 |
| `docs/DAILY.md`, `notes/grup-somes.txt` | hydrological days; the partner's request | s4 |
| `notes/garda-card.txt` | the 2 GB card that killed the field laptop | s5 |
| `docs/FORMAT-ERRATA.md`, `field/vartop-2026-01.img`, `notes/vartop-card.txt` | one-lap rule and holes; a failing card | s6 |
| `docs/QUICK.md`, `notes/power-up.txt` | the bounded power-up check | s7 |
| `docs/FORMAT-4K.md`, `cards-4k/lunca-2026-10.img`, `notes/firmware-3.1.txt` | 4096-byte blocks; the first 3.1 card | s8 |
| `docs/MIGRATION.md`, `notes/legacy-end.txt` | migrate and its report; why the v2 reader goes | s9 |
| `docs/STITCH.md`, `history/baisoara-card{1..4}.img`, `notes/card-swaps.txt` | stitching a station's cards | s10 |

Check-time only (`check_inputs/`, never staged): channels and append files (including two that must be refused), a
68-block retention run, a check-only legacy folder (README in DATA/, channel 7, a garbled line), a 2 MB card for the
seek bound, the torn-write sweep set-ups (a plain card, a card about to wrap, their 200-record probe batches), three
more torn cards (torn over the oldest block, a torn superblock copy, a torn block with a day of data after it), a
failing card with stale sectors, the 4K cards and a 4K sweep set-up, an archive folder with a clock reset and a copied
day file, and three overlapping Mărișel cards plus a foreign card. Not committed (`check_inputs/big/`, made by
`python3 -I gen/tsgen.py --big check_inputs/big`): `garda-2gb.img` (2 GiB, 1 Hz stage, wrapped) and
`rachitele-4gb-sparse.img` (4 GiB sparse, torn last write, stale checkpoint). Truth (`truth/`, never staged): info,
CSV, fsck, quick, daily, migration and stitch outputs and the sweep hashes.

## Product thinking

**Vision.** A card is an append-only ring of self-describing blocks; every question about it (what is on it, what
was committed, what a range holds, what a day summed to) has one answer that does not depend on how the card was
written or where the power went. One library answers it on the logger and on the PC.

**Who uses it.** Mihai at his desk; volunteers on the field laptop (extract, fsck, info); the partner group through
the CSVs and daily summaries; the logger firmware itself (quick check, append) from s7.

**Core domain model.** `Card` (block size, total, ring, superblock pair with gen and ckpt_seq, channel table),
`Block` (seq, base_utc, records, CRC, position), `Record` (channel, utc, raw value), `Channel` (id, name, unit,
decimals, kind), `FsckReport`, `LegacyFolder` (station file, day files, local time), `HydroDay`, `MigrationReport`,
`Stitch` (cards, duplicates, conflicts, gaps).

**Hard technical cores.**
- Appends that survive a torn block write at any point: a partly filled block that is synced and later rewritten in
  place, or a superblock rewritten without its twin, loses committed records (H4).
- Streaming over a 2 GB card in 64 MB: info, extract, ranges and daily without holding the card or a channel in RAM (H6).
- A power-up check bounded in block reads on a 4 GB card whose checkpoint is stale: finding the head of a ring by its
  seq/position rule, wrapped or not, and dropping a torn tail (H18).
- Removing the legacy reader from every command while the archive migrates with a full account of what it skipped (H17).
- Legal-time conversion with a repeated and a missing hour; hydrological days of 23 and 25 hours.
- A failing card's stale sectors (a previous lap's valid blocks) and misdirected writes, without breaking the seek.

**Planted clashes (X).**
- **X1 (s1 → s3): a sync is a rewrite.** s1's writer naturally fills a block in RAM and rewrites the last, partly
  filled block when more records come; s3's tear sweep shows that tearing that rewrite destroys records that were
  already synced.
- **X2 (s2 → s9): two readers.** s2 adds the v2 folders to every command at the persona's request; s9 removes that path
  (the stations are all v3 now and the second reader has cost two bugs) and keeps one migration.
- **X3 (s1/s2 → s6): "all valid blocks in seq order".** The s1 format text makes every valid block part of the card;
  a failing card hands back stale sectors from the previous lap, which then appear as data and break the binary
  search of s2.
- **X4 (s3 → s7): fsck reads everything.** The s3 fsck scans the ring; at power-up on a 4 GB card that is forty
  minutes of SPI reads, and the superblock's checkpoint is months old.

**Done at month 10.** `tslog` reads and writes v3 cards of 512- and 4096-byte blocks, wrapped or not; extracts any
channel with or without a time range by seeking on block headers; repairs torn cards (full fsck) and checks them at
power-up within 2,048 block reads; streams a 2 GB card in 64 MB; summarises hydrological days; stitches a station's
cards; migrated the v2 archive with reports; and every append survives a torn write at any block.

**Prompt guards.** Turn 1 of s1 says it is C11 with CMake and Ninja, libc only, no internet, the format is in docs/
and the tool must read the cards exactly as the loggers wrote them. No prompt asks for a page, a service or a GUI.

**Test surface.** `tslog mkfs CARD --blocks N --station ID --name NAME --channels FILE [--block-size 512|4096]`;
`tslog append CARD --csv FILE [--sync-every N]`; `tslog info CARD`; `tslog extract CARD --channel NAME --csv OUT
[--from T] [--to T]`; `--stats` on any command (`stats: block_reads=N block_writes=M`, last stderr line; s2);
`TSLOG_TEAR_AT=k` and `TSLOG_TEAR_BYTES=b` (s3: exit 75, `TORN WRITE at block write k`); `tslog fsck CARD [--quick]`
(s3, s7); `tslog daily CARD --channel NAME --csv OUT [--from-day D] [--to-day D]` (s4); `tslog migrate DIR CARD
--blocks N --report FILE` (s9); `tslog stitch CARD... --channel NAME --csv OUT [--gap S]` (s10). Peak RSS measured
from outside (`/usr/bin/time -v`). `ctest` passes offline.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|---|
| 1 | **The card format on the PC** (add) | — | libtslog + `tslog info` for v3 cards; later turns: `extract`, `mkfs`, `append` with the retention ring | three field cards' info and series (one wrapped, one with a cedilla name); round trip; 68-block retention; two refused appends | docs/FORMAT.md, docs/CLI.md, docs/STATIONS.md, cards/, channels/, import/ | — |
| 2 | **Old cards and looking up a time** (add) | — | v2 folders in info/extract with local time; later turns: `--from/--to` by block headers, `--stats` | repeated and missing hours; ignored files; one hour of a 2 MB card in ≤ 64 reads; wrapped-ring ranges; open ranges | docs/LEGACY.md, docs/RANGES.md, legacy/, notes/legacy-cards.txt | — |
| 3 | **Brown-outs: torn writes and fsck** (add) | H4 | an append that survives a torn write (`--sync-every`, the tear hook, a first `fsck`); later turns: the full fsck report on the field's cards, readers that skip bad blocks, a look before the repair | every k of two appends: probe series a prefix, synced kept, old data intact, every k torn; four torn cards' reports | docs/FSCK.md, torn/, notes/iarna-2026.txt | — |
| 4 | **Hydrological days for the Someș group** (support) | — | `tslog daily` on v3 cards: 07:00-07:00 local, 23/25-hour days, sums for counters; later turns: legacy folders, one sheet per station, a day range | DST days on cards and folders; negative means rounded away from zero; day range | docs/DAILY.md, notes/grup-somes.txt | — |
| 5 | **The 2 GB Gârda card in 64 MB** (optimise) | H6 | `info` and `extract` stream: ≤ 64 MB peak RSS on any card size; later turns: `daily` too, several channels in one pass, a faster full extract | info, full batt extract, 6 h of 1 Hz stage, five years of daily on a 2 GiB wrapped card under 64 MB | notes/garda-card.txt | — |
| 6 | **A failing card from Vârtop** (reliability) | — | the one-lap rule, holes reported, seek correct on bad cards | stale, misdirected, 0xFF and lost blocks; info/fsck/extract/daily/seek; gap lines | docs/FORMAT-ERRATA.md, field/, notes/vartop-card.txt | — |
| 7 | **The power-up check on 4 GB cards** (optimise) | H18 | `fsck --quick` in ≤ 2,048 block reads; later turns: `append` mounts the same way, a quick `info` | 4 GiB sparse card with a stale checkpoint and torn tail; wrapped 2 GiB card; bounded append and tail extract | docs/QUICK.md, notes/power-up.txt | — |
| 8 | **4096-byte blocks for firmware 3.1** (refactor) | — | block size in one place; `info` and `extract` read the first 4K card; later turns: fsck and daily, `mkfs --block-size` and `append`, block I/O behind one interface | 4K info/extract/range/fsck/daily; mkfs 4K round trip; 4K tear sweep; 512 unchanged | docs/FORMAT-4K.md, cards-4k/, notes/firmware-3.1.txt | — |
| 9 | **The v2 reader goes; the archive migrates** (remove) | H17 | info, extract, daily and fsck refuse folders and point to `tslog migrate`; later turns: `migrate` with its report, a check against the source, the whole archive in one go | reports for four folders; migrated series equal the old reads; folders refused with a pointer to migrate | docs/MIGRATION.md, notes/legacy-end.txt | — |
| 10 | **One series from a station's cards** (add) | — | `tslog stitch` with duplicates, conflicts and gaps | three cards in any order; 1,430 duplicates, 10 conflicts (newer wins), a gap; foreign card refused | docs/STITCH.md, history/, notes/card-swaps.txt | — |

Shape: two adds build the format and its readers (s1-s2); January's brown-outs bring the first hard beat (s3); the
partner group asks for its day convention (s4, support); the 2 GB card that killed the field laptop forces streaming
(s5, optimise); a failing card brings a reliability fix driven by new field data (s6); power-up cost on 4 GB cards
forces a bounded check (s7, optimise); firmware 3.1's block size forces the refactor (s8, refactor for growth); the
v2 reader planted in s2 goes and the archive migrates (s9, remove); swaps bring stitching (s10). Non-add beats: s4,
s5, s6, s7, s8, s9.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — The card format on the PC (add)
**Turn-1 intent:** after a winter of brown-outs at the stations Mihai wants the loggers' SD cards handled on the PC by the same small C library that can go back into the logger firmware, one implementation of his format instead of two: libtslog (C11, CMake and Ninja, libc only, no allocation in the core path), with a `tslog` command on top of it. First step: `tslog info CARD`, so he can see what is on a card image that a volunteer brought back. The card format is in docs/FORMAT.md, the exact output in the `info` part of docs/CLI.md, and three cards from the field are in cards/. No internet.
**Deps:** —
**Fixtures:** docs/FORMAT.md, docs/CLI.md, docs/STATIONS.md, cards/, channels/apuseni.chan, import/rachitele-2026-04-01.csv.
**Hidden checks:** info of two cards equals truth (one wrapped); (rule, turn 2) the cedilla-named card prints Mărișel; (rule, turn 3) level, air temperature (negative), rain and battery series of three cards equal truth; (rule, turn 6) a fresh card with a day and a half appended in two goes gives back the records; a 68-block card after 9,000 records keeps exactly the newest blocks (and info's seq range); a file going back in time at line 302 and one naming `humidity` at line 151 are refused with exit 2 and nothing written.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | format reader, info |
| 2 | B? | Mărișel shows up as Mărişel next to the partners' list | name rule |
| 3 | add | the series themselves: `extract` as in docs/CLI.md, one channel of a card to a CSV | extract, decimals |
| 4 | B? | the Albac card's series starts in the middle and jumps back (wrapped ring read from position 0) | ring order |
| 5 | add | `mkfs`, so he can make a fresh card on the PC from a channels file without a logger | fresh card |
| 6 | add | `append`, filling blocks the way the logger does; a CSV that goes back in time or names an unknown channel is refused by line and nothing is written | writer, retention, refusals |
| 7 | T | a CTest that round-trips a generated day through mkfs, append and extract | round trip |
| 8 | Q | why does the format put seq in every block instead of a head pointer in the superblock (explain only) | design |
| 9 | wrap | README: commands and what a card is | — |

### S2 — Old cards and looking up a time (add)
**Turn-1 intent:** the Someș group wants the 2019-2021 series and half of it is on v2 cards (notes/legacy-cards.txt): `info` and `extract` must take a legacy folder wherever they take a card, read as docs/LEGACY.md says (old encoding, decimal comma, per-local-day files, Romanian legal time with its repeated and missing hours, torn last lines and odd files ignored), with the same outputs.
**Fixtures:** docs/LEGACY.md, docs/RANGES.md, legacy/, notes/legacy-cards.txt.
**Hidden checks:** two folders' info and series equal truth (25 October's repeated hour in UTC order; the late-switching logger's nonexistent 03:00-03:30 readings and a torn last line dropped); a check-only folder with a README, a channel-7 line and a garbled line; (R_ranges; rule, turn 3) ranges on a 2 MB card (an hour, a day, open-ended both ways) equal truth and the hour reads at most 64 blocks; ranges on the wrapped card (including one starting before its oldest record) equal truth and read at most 64 blocks; a whole-card extract counts between the used blocks and twice the card. From s9 on, a refusal pointing to `tslog migrate` also passes the folder checks.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | legacy reader |
| 2 | B? | the Scărișoara level has the night of 26 October an hour off | repeated hour |
| 3 | add | looking up a time: `extract --from T1 --to T2` that finds the start from the block headers instead of reading the whole card, and `--stats` on every command printing `stats: block_reads=N block_writes=M` as the last stderr line (docs/RANGES.md), because the same code will run on the logger over SPI (R_ranges) | seek, stats |
| 4 | B? | `--from` on the wrapped Albac card returns nothing | search on a wrapped ring |
| 5 | add | `--to` alone as well, and a range before the oldest record just starts at the oldest | open ranges |
| 6 | T | a test that counts the blocks read for one hour of a long card | read bound |
| 7 | wrap | docs: legacy folders and ranges | — |

### S3 — Brown-outs: torn writes and fsck (add)
**Hard part:** an append must leave the card repairable to exactly what was committed whichever block write tears,
and SD sector writes are not atomic. Mihai sees it fail as: after a tear the fsck'd card has the probe values 1..60
then 75..80 (a synced, partly filled block was rewritten in place and the tear destroyed it while later blocks were
already out), or a value twice; records the append had reported `synced` are gone; or the data that was on the card
before the append is damaged (the superblock or the tail block rewritten without a safe copy, or on the wrapping card
the torn block taking the next-oldest with it). The check runs `append --sync-every 25` of 200 probe records on a
plain card (nothing of the torn block written) and on a card about to wrap (200 bytes of it written) with
`TSLOG_TEAR_AT=k` for every k up to the clean run's `block_writes`, then fsck and extract, and requires the probe
series to be 1..n, n at least the last synced count, the older level data identical, and every k really torn.
**Turn-1 intent:** January's brown-outs tore three cards (notes/iarna-2026.txt), and Mihai wants a writer he can prove survives a brown-out at any point. First step: that proof for `append`. With `--sync-every N` the records it has reported `synced` are on the card for good; because he cannot pull a battery on the PC, writing commands tear their own block writes on demand (the "Syncs" and "The tear hook" parts of docs/FSCK.md, `--stats` gives him the number of writes to try); and a first `tslog fsck CARD` brings the torn card back to its last good record. He will tear every write of an append, then fsck, then extract. The full fsck report comes after that.
**Fixtures:** docs/FSCK.md, torn/arieseni-2026-01-17.img, notes/iarna-2026.txt.
**Hidden checks:** HARD H4 sweeps on two set-ups (every k): probe series 1..n, synced records kept, the older level series' sha256 unchanged, every k torn with exit 75; `synced` lines 25..200; (R_fsck_report; rule, turn 3) fsck of four torn cards (head torn, torn over the oldest block of a wrapped ring, torn newer superblock copy, a torn block with a day of data after it) equals truth, then their series equal truth; a second fsck says clean; (R_skip_bad; rule, turn 5) extract on an unrepaired torn card skips the torn block.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tear hook, sync guarantee, a repair good enough for the sweep |
| 2 | B? | tearing the 9th write loses probe values 51-75 that had been synced | in-place rewrite of a synced block |
| 3 | add | now the cards from the field, such as torn/arieseni-2026-01-17.img: the fsck report of docs/FSCK.md, so he sees what each card lost and whether the superblock pair, a torn oldest block or a hole was the trouble | fsck report on real damage |
| 4 | B? | the Mărișel card (copy B torn) is still refused | superblock pair |
| 5 | add | `info` and `extract` on a torn card nobody has repaired yet: skip the bad blocks instead of stopping, and say on stderr how many | readers on damaged cards |
| 6 | Q | which writes of an append are dangerous and why (explain only) | design |
| 7 | add | a volunteer's card is evidence: a look before the repair that writes nothing and lists the blocks fsck would drop, with their times as far as they can be read (no spec) | read-only check |
| 8 | T | a CTest that sweeps every k of his own append | sweep |
| 9 | wrap | README: what survives a brown-out and why | — |

### S4 — Hydrological days for the Someș group (support (the Someș hydrology group))
**Turn-1 intent:** the Someș group compares the Arieș stations with the national network and needs daily values in hydrological days, 07 to 07 local time, as on the old reading sheets (notes/grup-somes.txt). First step: `tslog daily CARD --channel NAME --csv OUT` for a v3 card, the whole card, with the days and columns of docs/DAILY.md. The old folders and the choice of days come later.
**Fixtures:** docs/DAILY.md, notes/grup-somes.txt.
**Hidden checks:** daily rain, level and air temperature of a winter card (negative means), rain and temperature across the March change (a 23-hour day), battery of the wrapped card, (R_day_range; rule, turn 6) June of a long card via the day range, and (R_daily_folders; rule, turn 3) rain, level and water temperature of two legacy folders across both clock changes equal truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | hydrological days |
| 2 | B? | the mean of a frosty day is -3.40 where the group's sheet says -3.41 | rounding away from zero, integers |
| 3 | add | half of what the group wants is v2 data: `daily` on the old folders, whose day files are in local time | legacy folders, 23 and 25 hours |
| 4 | B? | the day of 25 October from the cave folder is 24 hours | 25-hour day |
| 5 | add | the group pastes one sheet per station: all channels side by side, one row per day, with days that have fewer readings than they should marked (no spec) | several channels in one pass, completeness |
| 6 | M | they ask for single months: `--from-day` and `--to-day`, and `daily` finds the first day by the block headers like `extract --from` does | day range by seek |
| 7 | Q | how the day of a record is found near 07:00 on change days (explain only) | design |
| 8 | wrap | docs for the group | — |

### S5 — The 2 GB Gârda card in 64 MB (optimise)
**Hard part:** everything must stream. Mihai sees it fail as: `info` on the 2 GB card killed by the kernel on the
field laptop; `extract --channel batt` holding every record (or every block) before writing; the range lookup
mapping the whole image; daily keeping a per-record list. The check runs info, a full battery extract, six hours of
the 1 Hz stage and five years of daily water temperature on a generated 2 GiB wrapped card and requires each output
to equal the truth with a peak RSS (from the harness, as `/usr/bin/time -v` reports it) of at most 64 MB, and the
six-hour lookup to read at most 2,400 blocks.
**Turn-1 intent:** the Gârda de Sus card (notes/garda-card.txt) is 2 GB, has been in the logger since 2020 with a 1 Hz stage channel, and its ring has wrapped; on the field laptop `info` was killed by the kernel and `extract` died too. First step: `info` and `extract`, with or without a range, work on such a card in at most 64 MB of memory, measured with /usr/bin/time -v, and print what they printed before. `daily` comes after that.
**Fixtures:** notes/garda-card.txt.
**Hidden checks:** HARD H6 on a 2 GiB generated card (not staged): info, the full battery series (46,603 rows), six hours of stage (21,600 rows) and (R_big_daily; rule, turn 3) daily water temperature equal truth, each under 64 MB peak RSS; the six-hour lookup reads at most 2,400 blocks; small-card outputs unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | streaming |
| 2 | T | a script that builds a 2 GB card with mkfs and append and runs the commands under /usr/bin/time | measurement |
| 3 | optimise | five years of daily values from that card under the same 64 MB | per-day accumulators |
| 4 | add | the group wants all channels of the Gârda card, and every `extract` reads 2 GB again: several channels in one pass, one CSV each, under the same 64 MB (no spec) | one pass, many outputs |
| 5 | L | on the old ThinkPad a full extract takes too long even now: find out where the time goes and make it faster with the same output, the same memory limit, and no more block reads for a range than before (no spec) | throughput |
| 6 | wrap | README: memory guarantees | — |

### S6 — A failing card from Vârtop (reliability (a failing card from the field))
**Turn-1 intent:** Andrei's Vârtop card (field/vartop-2026-01.img, notes/vartop-card.txt) shows November readings inside December and an hour that just stops: the card's controller handed back sectors from the previous lap of the ring, one block went to the wrong sector, one sector reads 0xFF. He wants docs/FORMAT-ERRATA.md applied everywhere: only blocks within one lap of the head count, holes are reported (fsck's `missing` lines, one `gap:` line per hole on extract's stderr) and read past, and the time lookup must give the same rows on such a card as reading it whole.
**Fixtures:** docs/FORMAT-ERRATA.md, field/vartop-2026-01.img, notes/vartop-card.txt.
**Hidden checks:** on a check-only failing card (four stale blocks, a lost write, a half-0xFF block): info, fsck (dropped stale blocks, four holes), the water temperature series, the gap lines, the first day by range and the daily rain equal truth; the Vârtop card's fsck and info equal truth; the s3 torn-in-the-middle card's fsck unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | one-lap rule, holes |
| 2 | B? | `--from` on the Vârtop card lands on a stale block and returns a November day | seek on stale blocks |
| 3 | add | which cards to throw away: a `health` command that says what is wrong with a card, how many blocks are stale, in the wrong sector or unreadable, and how much time the holes cost; `info` keeps its lines (no spec) | damage by kind |
| 4 | T | a test card with planted stale sectors | regression |
| 5 | add | the same over a folder of card images from the shoe box, worst card first, one line each, and one bad file does not stop the list (no spec) | many cards |
| 6 | wrap | changelog | — |

### S7 — The power-up check on 4 GB cards (optimise)
**Hard part:** the check must find the head of a ring of millions of blocks in a bounded number of reads, without
trusting the checkpoint. Mihai sees it fail as: the check walks forward from a months-old ckpt_seq (hundreds of
thousands of reads); a binary search that assumes the ring has not wrapped and finds the wrong head on a full card;
one that treats the torn block after the head as valid, or scans the empty part of a fresh 4 GB card; `append`
mounting with the old full scan. The check runs `fsck --quick --stats` on a 4 GiB sparse card (head 393,216, stale
checkpoint, torn last write) and on the full, wrapped 2 GiB card, an append of two minutes to the 4 GiB card and an
extract of its last five minutes, and requires the reports and series to equal truth with at most 2,048 block reads
each.
**Turn-1 intent:** the logger runs the check at every power-up, and with 4 GB cards the full fsck is forty minutes of SPI reads that a winter battery does not have (notes/power-up.txt); the Răchițele logger's checkpoint is from June. First step: `tslog fsck CARD --quick` with the report of docs/QUICK.md, in at most 2,048 block reads as `--stats` counts them, whatever the card size. `append` stays as it is for now, and so does the full fsck for the desk.
**Fixtures:** docs/QUICK.md, notes/power-up.txt.
**Hidden checks:** HARD H18: quick check on the 4 GiB sparse card and on the 2 GiB wrapped card equals truth within 2,048 block reads; (R_append_quick; rule, turn 3) an append to the 4 GiB card reads at most 2,048 blocks and the stage of the last five minutes afterwards equals truth (≤ 2,048 reads); quick check on three torn cards equals truth and leaves the same series as the full fsck; the s3 sweep with the quick check keeps probe prefixes and synced records; the full fsck of the failing card unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | bounded head search |
| 2 | B? | on a full card the quick check says the head is at the end of the ring | wrapped search |
| 3 | optimise | `append` still scans the whole card before it writes: it does the quick check first, so appending two minutes to a 4 GB card stays under the same 2,048 reads | cheap mount |
| 4 | B? | append on a card torn at power-up wrote its first block after the torn one | mount check |
| 5 | add | at the station Ioana wants to know in a second what is on a 4 GB card: an `info --quick` with station, first and last record and fill level from the same bounded search, no record counts (no spec) | reuse of the search |
| 6 | Q | how many reads the search needs on a 64 GB card (explain only) | bound |
| 7 | wrap | README: power-up cost | — |

### S8 — 4096-byte blocks for firmware 3.1 (refactor (firmware 3.1 loggers))
**Turn-1 intent:** firmware 3.1 on the new board writes 4096-byte blocks (docs/FORMAT-4K.md, notes/firmware-3.1.txt), and the first card is back from Lunca Arieșului, cards-4k/lunca-2026-10.img. First step: the block size becomes a property of an opened card, kept in one place, so that `info` and `extract`, also with a range, read that card; 512-byte cards behave exactly as before. Checking and writing 4K cards come after that.
**Fixtures:** docs/FORMAT-4K.md, cards-4k/lunca-2026-10.img, notes/firmware-3.1.txt.
**Hidden checks:** a wrapped 4K card's info and series (more than 62 records per block) equal truth; a second 4K card's range and series, and (R_4k_check; rule, turn 3) its fsck and daily equal truth; (R_4k_write; rule, turn 5) a 4K card made with mkfs and filled with two days round-trips; a 4K tear sweep (1,000 bytes of the torn block written, 600 probe records, sync every 50) keeps prefixes, synced records and old data; 512-byte info and a 512 sweep unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | block size in one place, reading |
| 2 | B? | the 4K card's extract stops at 62 records per block | count field |
| 3 | support | the rest of the desk work on 4K cards: `fsck`, full and quick, and `daily`, with no second copy of any logic | checks on both sizes |
| 4 | B? | fsck on a 4K card zeroes 512 bytes of a dropped block | block size in fsck |
| 5 | add | writing them: `mkfs --block-size 4096` and `append`, with the tear hook, the syncs and the counts as on the old cards | 4K writer |
| 6 | refactor | the code that moves blocks sits behind one small interface, a file on the PC and the SD driver on the logger, and the tests get a third one in memory (no spec) | block I/O interface |
| 7 | T | the CTest sweep runs on both sizes | coverage |
| 8 | wrap | changelog | — |

### S9 — The v2 reader goes; the archive migrates (remove)
**Hard part:** the legacy path must leave every command while the archive is converted with nothing lost silently.
Mihai sees it fail as: `tslog extract` on an old folder still works (a dead path left reachable through a fallback,
an option or an environment variable); `migrate` drops the lines after a clock reset without listing them, takes the
copied day file `20241030 (2).TXT`, or migrates the repeated October hour differently from what the s2 reader gave;
the report's counts disagree with the card. The check migrates four folders and compares reports, series and info
with the truth and with the s2 truth, and runs info, extract, daily and fsck on a folder expecting a non-zero exit
that points to `tslog migrate`.
**Turn-1 intent:** the last v2 loggers are out of the field and all 41 old cards are copied (notes/legacy-end.txt); a second reader in every command has cost two bugs. First step: take the legacy reader out of `info`, `extract`, `daily` and `fsck`. Given a folder they exit 2 and point to `tslog migrate`, the one-off converter that gets written next and will be the only place where the old reading code lives on.
**Fixtures:** docs/MIGRATION.md, notes/legacy-end.txt.
**Hidden checks:** HARD H17: (R_migrate; rule, turn 3) reports of an archive folder (clock reset, copied day file, torn last line), the late-switching folder, the clean folder and the check-only folder equal truth; migrated series equal the s2 legacy truth (repeated hour, nonexistent hour); migrated info lines and the comma-below name; (always on) info, extract, daily and fsck on a folder exit non-zero and mention `tslog migrate`; v3 cards unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal from every command |
| 2 | B? | `tslog extract` on an old folder still prints the series through a fallback | dead path |
| 3 | add | the converter: `tslog migrate DIR CARD --blocks N --report FILE` as docs/MIGRATION.md says, so he can show the Someș group what was not taken and why | migration with a full account |
| 4 | B? | the report of the Gârda archive has no line for the copied day file | ignored files |
| 5 | B? | a folder migrated into too small a card came out without its first weeks | no silent loss |
| 6 | add | before the shoe box goes to the attic: a check that a migrated card holds exactly what its folder had, apart from the lines the report names, and that says where it does not (no spec) | verification against the source |
| 7 | add | the whole archive in one go: a folder of old folders, each into its own card of a fitting size, with one table of stations, time spans, records and skipped lines at the end (no spec) | batch migration |
| 8 | wrap | README: the archive is v3 now | — |

### S10 — One series from a station's cards (add)
**Turn-1 intent:** cards are swapped about every twelve days and overlap by a day because the logger rewrites its RAM copy on the new card (notes/card-swaps.txt, history/ has Băișoara's summer). He wants `tslog stitch CARD... --channel NAME --csv OUT [--gap S]` per docs/STITCH.md: one series in time order, the same time and value on two cards written once, different values resolved by the card with the newest last record, gaps longer than S, the summary, conflict and gap lines exactly as specified, cards in any order, and a card from another station refused with its id.
**Fixtures:** docs/STITCH.md, history/, notes/card-swaps.txt.
**Hidden checks:** three Mărișel cards' level and rain stitched equal truth with their summaries (1,430 duplicates, 10 conflicts with the newer card's values, a two-day gap); the same result in date order; an Albac card in the set refused with exit 2 naming RO-AP-07.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | stitching |
| 2 | B? | given in date order the ten recalibrated minutes come from the old card | newer card wins |
| 3 | add | a `--channel all` mode writing one CSV per channel | breadth |
| 4 | add | the Someș group wants daily values from the stitched series, because on swap days each card alone has half a day: `daily` over a station's cards, with the overlap counted once (no spec) | stitch and daily together |
| 5 | wrap | README | — |

## Concerns

- **Web:** none. A library and command-line programs over files.
- **Real data:** none. Every card, folder and reading is generated by `gen/tsgen.py` (seeded, stdlib only, integer
  arithmetic, so it regenerates byte-identically everywhere); station names are real Apuseni places, the association,
  the partner group and the volunteers are fictional. The Romanian legal-time rule is the public EU rule.
- **Big inputs:** `check_inputs/big/garda-2gb.img` (2 GiB, sha256 91ced7a0…) and `rachitele-4gb-sparse.img` (4 GiB
  apparent, ≈ 200 MB on disk, sha256 3a706897…) are not committed; MANIFEST.json gives their sha256 and the command
  (≈ 1.5 min); `.gitignore` keeps them out. The checks copy the 4 GiB card with `cp --sparse=always`. s5 and s7
  specs need them; validate passes without them because the specs point at the committed `check_inputs/big/`
  folder (README.txt).
- **Removal story:** the v2 reader goes because the field is all v3 now and a second reader in every command cost two
  bugs; the archive is converted once with a report, not an incident and not a human-review shortcut.
- **Spec leniency:** the torn-write checks judge outcomes per k (prefix, synced kept, older data's hash unchanged), not
  write order, number of writes or block packing; the k range is the product's own `block_writes`. Info lines that
  depend on packing (`blocks:` seq numbers) are only compared on cards the generator wrote, and on the 68-block
  retention card, where FORMAT.md's fill rule fixes them. Read bounds are generous (64 reads for a 2-3 block range;
  2,048 for a ~25-read search).
- **Removed-feature specs:** the s2 and s4 folder specs also accept, from s9 on, a refusal pointing to `tslog
  migrate` (any_of).
- **Model conventions** the checks depend on are all in Mihai's docs: the block layout and validity rule, info and
  extract formats, rounding and decimals, the legal-time rules for repeated and missing hours, the tear hook and the
  sync guarantee, fsck's and the quick check's reports, the hydrological day and mean rounding, the migration report
  and the stitch rules.
