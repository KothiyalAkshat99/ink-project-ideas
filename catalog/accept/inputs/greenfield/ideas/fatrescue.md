# fatrescue — disk-image reader and file recovery for FAT/exFAT media (C11, CMake + Ninja, greatest tests, SQLite job database from s6, libjpeg/libpng thumbnails for a printable customer report from s9, offline, no web)

**Status:** new (ported to the green-field pipeline 2026-12-11: s9 HTML report replaced by a Markdown/plain-text report + PNG thumbnails and contact sheet; checks + flat truth added) · **Domain:** storage / hardware / forensics · **Depth:** 5/5 · **Shortlist rank:** 7

**Persona:** Oskar, 38, runs a one-man computer repair shop in Gdańsk, Poland, after ten years writing C for
point-of-sale terminal firmware. Customers bring broken camera cards, USB sticks and dashcams; he images everything
with dd/ddrescue first and works only on the image. The tools he has are Windows trials or dump 40,000 nameless files.
Strong C and debugging, knows FAT from the 90s, weak on exFAT and long-file-name Unicode. Senior and careful. He
refuses any step that could write to an original medium.

**Why not an existing tool:**
- PhotoRec carves everything but loses names and folders.
- TestDisk is interactive and hard to script.
- The commercial tools are Windows-only and opaque.
- He wants one tool that lists what's really there (with names and dates), recovers deleted files where the file
  system still knows them, carves only what's left, tells him how sure it is, and writes a report he can give the
  customer.

## Stack

**Language / toolchain:** C11, gcc 13, CMake 3.28 + Ninja; unit tests with greatest via `ctest`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| greatest 1.5 | header-only unit tests for BPB parsing, FAT12 nibble packing, LFN checksums, exFAT SetChecksum | `third_party/greatest.h` | s1 |
| glibc iconv | OEM code-page tables (CP852, CP437, CP1250) for 8.3 names; part of libc, nothing to vendor | libc | s2 |
| SQLite 3 (system) | per-customer job database: image SHA-256, every found/recovered/carved file with extents and status, carve checkpoints for resume | pkg-config `sqlite3` | s6 |
| libjpeg + libpng (system) | thumbnails of recovered photos for the customer report (decode → scale → PNG files + one PNG contact sheet); never used to judge recovery | pkg-config `libjpeg`, `libpng` | s9 |

**Kept hand-written (the measurable core):** MBR/GPT and BPB parsing, FAT12/16/32 and exFAT readers, LFN binding,
deleted-entry recovery, the JPEG validator (own Huffman walk to EOI) and the MP4 box walker/reassembler, bad-sector
mapfile handling. No libfat/exfat-fuse/libtsk (Sleuth Kit) or PhotoRec code is used, and libjpeg is deliberately
not the JPEG validator: its error recovery fills grey blocks and "succeeds" on half-overwritten files, which is
exactly the s3 trap.

**System libraries (pkg-config):** sqlite3 (s6), libjpeg + libpng (s9). Everything stays read-only on the image.

**Vendoring:** `third_party/greatest.h`, an INTERFACE target in CMake, no
FetchContent; system libraries via `pkg_check_modules`. `third_party/` and `build/` are gitignored; the session
package carries `third_party/`.

**Growth set:** s1 vendors greatest. s6 links system sqlite3 (Oskar tells the model it is on the machine, for the
job list). s9 links system libjpeg/libpng (tells the model they are there, for the thumbnails). Nothing else is added
later.

**Size:** `third_party/` < 0.1 MB, gitignored. Tracked repo < 2 MB: every image (≤ 240 MiB apparent, all sparse; at most
~280 MiB of images per session) sits in `images/` (gitignored) before the session; job databases and recovered output are
gitignored.

## Feasibility

**Verdict: FIX** (image sizes, s10 session mix), checked 2026-12-07.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | C11 + greatest header; system sqlite3, libjpeg, libpng are on jade (pkg-config) |
| Run offline | PASS | works on image files only, read-only |
| Assets obtainable | PASS | customer media images are written by a purpose-built FAT12/16/32 + exFAT + MBR/GPT writer (real on-disk semantics, verified with pyfatfs, sgdisk and an independent exFAT reader); content is procedural JPEGs with hand-built EXIF + thumbnails and real H.264 MP4s from ffmpeg's test pattern; no customer data |
| Testable objectively | PASS | the writer knows every file, extent, deletion, overwrite and carve range: truth has MD5s, statuses (recoverable/partial/overwritten), byte offsets, damaged ranges |
| Size | FIX → PASS | no image over 240 MiB apparent size (was 128 GB / 256 GB sparse, then 1–2 GiB); one session's images stay under 300 MB even written dense; the s9 240 MiB dense card (960 photos, ≈ 190 MB of data) is generated in ≈ 15 s |
| Growth | PASS | 10 sessions across FAT32 → names → deletion → exFAT → damage → carving + job DB → fragmented MP4 → FAT12/16/GPT → speed + report → a colleague's first jobs |
| Vendored weight | PASS | `third_party/` < 0.1 MB |

**Fixes applied:**
- Image sizes (clean-up 2026-12-11: every session's images under 300 MB written dense): s1 wedding card 2 GB → 48 MiB
  (FAT32 with 512-byte clusters, as Windows formats small cards); s4 exFAT card "128 GB SDXC" → a 96 MiB camera card
  formatted exFAT; s8 "256 GB stick" → an 80 MiB GPT stick; s9 "128 GB jobs" → a 240 MiB fully used card with 960
  photos (generated). Timing budgets rescaled (ls < 1 s, carve the 240 MiB image < 15 s, RSS < 128 MB, i.e. well under
  the image size). Oskar's questions about
  64 GB / 128 GB cards in L turns stay as questions (whether the big ones will be fine) and are answered by
  extrapolation, not by a fixture.
- s5 now has two images: `stick-damaged.img` (sector 0 garbage → backup boot sector, FAT1 wiped, ddrescue map with 3
  bad ranges) and `stick-fat-mismatch.img` (FAT1/FAT2 disagree in 12 entries); one image cannot carry both.
- s8 GPT stick: 2 listed partitions (FAT32 "Dane", exFAT "Zapas") + an unlisted FAT16 volume at the end; plus a copy
  with a broken primary header for the backup-GPT check.
- s10 reshaped: a bare main.c split request did not fit the product's life. It is now **Paweł's first jobs**
  (support / outside): his notes after a week with the tool (a 4K-sector stick, a stale FSInfo free count, a job
  database copied from Oskar's PC with a different image path, a question about what "orphan" means, an older gcc).

## Assets

**Where the persona keeps it:** `images/sN/` in the project folder (copies of his customer dd images; gitignored;
he keeps the originals elsewhere). Sparse files: the tester copies them with
`cp --sparse=always` / `tar -S`.
**Local set:** `assets/fatrescue/` (this repo): generator + truth + small samples committed (~2.6 MB); the 18 other disk images (1.1 GiB apparent, ≈ 330 MB on disk, sparse) are generated by `gen/make_images.py` and listed in `MANIFEST.json` (committed: false). One image per card (the clean-up dropped the older duplicate cards).

| Material | Source / licence | Size (on disk / apparent) | Sessions / checks |
|---|---|---|---|
| `s1/sd-wedding.img`: MBR at 8192, FAT32 512-byte clusters, 2,124 files in 30 folders: 1,900 camera JPEGs (8.3 only) in two DCIM folders, a PC-made LFN folder, a laptop backup, 10 photos split into 2–4 cluster runs, an MP4, a cluster-chain loop; `stick-nombr.img` superfloppy FAT16 | generated (`gen/make_images.py` + `gen/fsimg.py`, seed 5) | 30 MB / 48 MiB + 16 MiB | s1 listing, stat, loop, superfloppy |
| `s2/stick-polish.img`: FAT16 with CP852 8.3-only names (`ZAŻÓŁĆ.TXT`), Polish LFNs, an emoji LFN (surrogate pair), an orphan LFN (bad checksum), `raport.txt`/`Raport.txt` twins | generated | 0.3 MB / 64 MiB (+ `stick-attrs.img` 32 MiB) | s2 X3 names, collisions |
| `s3/sd-deleted.img`: whole DCIM folder deleted (45 photos), then 5 overwritten by later photos (3 partially, 2 fully) | generated | 4 MB / 40 MiB | s3 deleted recovery |
| `s4/sdxc-exfat.img`: exFAT (boot checksum, bitmap, up-case table), 40 photos with UTC offsets +60/+120, NoFatChain videos and 2 interleaved (FAT-chain) videos, a 3-run photo, `Łąka.jpg`, a video with ValidDataLength < DataLength, VolumeDirty, 5 deleted entries | generated | 34 MB / 96 MiB | s4 X1 exFAT |
| `s5/stick-damaged.img` + `.map` (ddrescue mapfile format), `stick-fat-mismatch.img` (also 2 cross-linked pairs, 3 lost chains), `unreadable.img` | generated | 6 MB / 2 × 40 MiB + 8 MiB | s5 reliability |
| `s6/sd-formatted.img`: 120 JPEGs (EXIF thumbnails, 5 progressive, 3 fragmented) then a quick format | generated | 15 MB / 40 MiB | s6 carving, job DB |
| `s7/drone.img`: exFAT; main video + proxy written interleaved in 1 MiB runs (moov at end), both deleted; a third video whose middle a later photo overwrote | generated | 33 MB / 96 MiB | s7 X2 MP4 reassembly |
| `s8/dashcam-fat16.img`, `floppy.img` (FAT12, 1.44 MB), `stick-gpt.img`, `stick-gpt-primary-broken.img`, `mbr-extended.img` | generated | 23 MB / 225 MiB | s8 FAT12/16, GPT, backup GPT, unlisted volume |
| `s10/stick-4kn.img` (4096-byte sectors), `card-fsinfo-stale.img`, `pawel-notes.txt` | generated | 2 MB / 104 MiB | s10 Paweł's notes |

**Generated (not stored):** `make_images.py --scale` writes `s9/big-dense.img` (240 MiB, ≈ 190 MB on disk, 960
photos in 8 folders, ≈ 15 s) for the timing and report checks. The s9 old job database and the s10 moved job database
come from the product's own earlier sessions (the tester copies and edits them), since their schema is the product's.
**Truth:** `truth/sN-*.json` per image: every file with size, MD5, local mtime, status (live / recoverable / partial /
overwritten / deleted), allocation (NoFatChain / FAT chain), carve offsets for s6, damaged ranges and files for s5,
partition tables for s8. All live files were read back with pyfatfs (FAT) and an independent exFAT reader: MD5s match.
**Gaps / synthesised stand-ins:** no real customer media (private by nature). Photos are procedural landscapes (no
people), videos are ffmpeg test patterns: realistic in structure, not in content.

## Product thinking

**Vision.** Read-only, honest recovery from images. It understands the partition table and the FAT/exFAT file system
properly, lists and extracts the live tree with correct names and timestamps, recovers deleted entries, carves
unallocated space for photos and videos (even fragmented ones), and reports per file how confident it is.

**Who uses it and why.**
- Oskar: daily customer jobs.
- His customers: receive the recovered folder and the report.
- A colleague in another town: wants it later.

**Core domain model.**
- `Image`: a read-only file with a sector size, plus an optional ddrescue mapfile of bad regions.
- `Volume`: a partition (MBR/GPT entry) with a file system type.
- `FsReader` vtable: FAT12/16/32 or exFAT.
- `Entry`: a name (LFN/8.3/exFAT UTF-16), attributes, timestamps with their zone semantics, size, a first cluster, a
  `Extent` list, and a status (live/deleted/orphan/carved).
- Extents are a cluster-run list and never assumed contiguous unless stated.
- `Recovery` result: extents + a confidence + a reason.
- `Report`: CSV + a text summary; from s9 a printable customer report (Markdown / plain text, ≤ 80 columns) with PNG thumbnails and one PNG contact sheet.
- `Job` (s6+): a SQLite database per workstation: jobs keyed by image SHA-256 (not path), found files with extents,
  status, confidence and MD5, carve checkpoints; schema version + ordered migrations.

**What makes it grow over months.**
- New media (exFAT on 64 GB+ cards, GPT on big sticks, old FAT12 floppies/dashcams).
- New damage (a wiped FAT, bad sectors), new file types (MP4 from the drone), customers' languages (Polish names),
  bigger images, and a colleague.

**Hard technical cores.**
- BPB parsing and validation (backup boot sector at sector 6 on FAT32), FAT12 packed 12-bit entries, cluster chains
  with loop detection.
- LFN sequence + checksum validation, 8.3 names in OEM code page CP852 ("ŁÓDŹ" in 8.3 uses 0x9D etc.).
- exFAT: allocation bitmap, the NoFatChain flag, the up-case table, file/stream/name entry sets with checksums, UTF-16
  surrogates.
- FAT timestamps (local, 2 s resolution, 10 ms field) vs exFAT UTC-offset fields.
- Deleted entries: FAT first byte 0xE5 (first char lost; LFN may still hold it), exFAT InUse bit cleared.
- Overwritten-cluster detection.
- JPEG carving with structure validation (markers, Huffman decode to EOI) and MP4 box walking with fragmentation
  (moov at the end, mdat chunk offsets pointing into other clusters).
- The FAT2 mirror when FAT1 is damaged.
- Streaming over whole-card images with bounded memory, with resumable carving (checkpoints in the job database).

**Done at month 10.** `fatrescue` reads MBR/GPT and FAT12/16/32/exFAT images. It lists, extracts and recovers
deleted files with names, folders and correct dates. It carves JPEG and fragmented MP4 from unallocated space with
confidence levels, handles bad-sector maps and a damaged FAT, streams whole cards with bounded memory (a full card in seconds, resumable), keeps every job in a SQLite database, writes a
customer-readable report with thumbnails, and has survived a colleague's first week of real jobs.

**Prompt guards.**
- Turn 1 each session says the images are in `images/` in the project folder and are copies (originals kept elsewhere).
- Every image is placed in images/sN/ before the chat. The s9 240 MiB dense image is generated and placed before
  that session.
- Q turns ask for an explanation only, no changes yet.
- Turn 1 of s1 names the vendored set (greatest in `third_party/`, no internet so nothing else); s6 and s9 name
  sqlite and libjpeg/libpng. The environment sets the offline variables. No prompt ever
  asks to install or download anything.

**Product over months:** list a FAT32 SD image → extract with names, dates and Polish names (clash) → deleted files on
FAT → exFAT (clash) → damaged FAT + bad sectors → JPEG carving + job database → fragmented MP4 carving (clash) → GPT, multi-partition,
FAT12/16 → speed on a full card + printable customer report (text + PNG contact sheet) + remove a mode → Paweł's first jobs (4K sectors, FSInfo, moved job DB).

**Planted clashes (X):**
- **X1 (s1–s3 → s4): FAT chains vs exFAT.**
  - All s1–s3 images are FAT32, so the natural design reads a file by "first cluster → follow the FAT chain until EOC",
    and the "free space" for later carving is "FAT entry == 0".
  - In s4 a camera card formatted exFAT arrives. There, contiguous files have the NoFatChain flag with FAT entries left at 0.
    Following the FAT returns garbage or a single cluster, and allocation lives in a bitmap, not the FAT.
  - Directory entries are 32-byte entry sets with their own checksum. The FsReader and the free-space model have to
    be redesigned, and the s3 deleted-file logic (FAT-based) must work from the bitmap.
- **X2 (s3 → s7): contiguous recovery vs fragmented video.**
  - s3 deleted-file recovery naturally assumes the clusters after the first cluster are contiguous (the chain is gone
    on deletion), which is right for the s3 JPEGs.
  - In s7 a drone/dashcam card had two MP4 files written at the same time (video + proxy), so their clusters
    interleave in 1 MB runs, and moov is at the end.
  - Contiguous recovery gives unplayable files. The MP4 box structure (stco/co64 chunk offsets, stsz sample sizes) has
    to be used to find and validate the fragments.
- **X3 (s1 → s2): ASCII/UTF-8 names vs real code pages.**
  - s1 images only have ASCII names.
  - In s2 a Polish customer's stick was formatted on Windows with CP852 8.3 names (some without LFN, from an old
    camera), LFNs with surrogate-pair emoji, and an LFN whose checksum doesn't match its 8.3 entry (an orphaned LFN).
  - Names come out as mojibake, or the wrong LFN gets attached to the wrong file.

**Fixtures:**
- `gen/make_images.py` + `gen/fsimg.py` are a purpose-built Python FAT12/16/32 + exFAT image writer (formats, writes files with chosen cluster
  placement, deletes with real on-disk semantics, overwrites, fragments) plus MBR/GPT writers.
- Content: real-structured JPEGs (Python-encoded baseline with EXIF) and MP4s (box-correct with stub samples), with
  truth MD5s.
- truth.json holds the full tree, the deleted entries and recoverability (full/partial/overwritten), the carved file
  ranges and the expected names/dates.
- Bad sectors come from a ddrescue mapfile plus zeroed regions.

**Test surface:**
- `fatrescue info IMG` (partitions/volumes CSV).
- `fatrescue ls IMG [--deleted]` (CSV: path, size, times, status, confidence).
- `fatrescue get IMG OUTDIR [--deleted]`.
- `fatrescue carve IMG OUTDIR`.
- `fatrescue report IMG --out DIR` (s9: `report.md` + `thumbs/*.png` + `contact-sheet.png`; QA checks text, counts and PNG sizes, not pixels).
- `fatrescue jobs [list|show ID]` (s6+), reading the job database.
- `ctest --test-dir build` must pass.
- The image is never modified: QA hashes the image before and after every run.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **What's on this SD image** (add) | his own C tool for customers' cards: reads a dd image of a camera SD and shows partitions and every file with size and dates as CSV; later turns add `stat` (one file's cluster runs), free space and per-folder totals | MBR with 1 partition at 8192; FAT32 BPB; 2,124 files in 30 folders; LFN long names; dates local 2 s + 10 ms; cluster chain loop → error not hang; image unchanged (hash); a "superfloppy" (no MBR) stick | images/s1: sd-wedding.img (48 MiB sparse), stick-nombr.img | start, B?, Q, L, add, add, M, C?, wrap | greatest.h in `third_party/` |
| 2 | **Get them out, with proper names** (add, **X3**) | copy everything out with folders, correct dates and correct names; first a customer's stick with Polish names | extract MD5s; mtime set on extracted files; CP852 8.3 "ZAŻÓŁĆ" → correct UTF-8; orphan LFN with bad checksum not attached (8.3 name used + note); emoji LFN surrogate pairs; name collision on case-insensitive target; volume label | images/s2/stick-polish.img | start, X, B?, add, support, M, add+T, wrap | none new (glibc iconv) |
| 3 | **Deleted photos** (add, X2 setup) | customer deleted the whole DCIM folder; list the deleted files and say for each whether it is complete, partial or overwritten | 0xE5 entries; first char from LFN when present else "_" + note; contiguity assumption correct for 40/45; 3 partially overwritten (detected by JPEG validation, marked partial); 2 fully overwritten → not "recovered"; deleted dir recovered with children; no live file overwritten by recovery naming | images/s3/sd-deleted.img | start, Q, add, B?, add+M, add, T, C?, L, wrap | none new |
| 4 | **The big exFAT one** (support, **X1**) | new customer: a camera SD formatted exFAT; list it and copy the files out like the FAT32 cards | exFAT boot region checksum; bitmap; NoFatChain files exact; fragmented files via FAT; up-case table for name compare; entry set checksums; UTC offset timestamps (+60 min Warsaw) ; deleted exFAT entries (InUse cleared) recovered; FAT32 images unchanged | images/s4: sdxc-exfat.img (sparse 96 MiB) | start, X, B?, add+Q, add, add, O?, L, wrap | none new |
| 5 | **Damaged media** (reliability) | stick with bad spots (ddrescue map present) and an apparently wiped first FAT; extract what is possible, say which files are damaged | FAT1 zeroed → FAT2 used with message; FAT1/FAT2 disagree in 12 entries → reported; mapfile bad sectors: files touching them marked "damaged at offset X", extract fills with zeros (stated); backup boot sector used when sector 0 is garbage | images/s5: stick-damaged.img + .map, stick-fat-mismatch.img | start, B?, Q, M, add, add, C?, wrap | none new |
| 6 | **Find photos without names + job list** (add) | card was formatted; no folders left, but the photos should still be in there: carve them, named by capture time with EXIF camera columns; later turns add the job list, carve progress, `jobs export` and resume | JPEG carving in unallocated space: 120 planted, ≥ 117 exact MD5; validate by Huffman scan to EOI (not just FFD8..FFD9); embedded EXIF thumbnail not carved as its own file (or marked); minimum size; carved files named by EXIF date; SQLite job DB keyed by image SHA-256; kill -9 resume without duplicates; batched commits ≤ 1.2× | images/s6/sd-formatted.img | start, B?, Q, M, add, L, T, reliability, L, wrap | none to vendor; link system sqlite3 via pkg-config |
| 7 | **The drone videos** (add, **X2**) | drone card: recovered videos won't play, photos were fine; get both back whole | 2 MP4s interleaved in 1 MB runs, moov at end; reassembly via stco/co64 + stsz validation; MD5 exact; 1 MP4 with missing middle → partial + playable prefix (stated); s3/s6 results unchanged | images/s7/drone.img (exFAT) | start, X, B?, add, add, add+M, add, T, O?, wrap | none new |
| 8 | **Old dashcams and big sticks** (support) | a dashcam with a tiny FAT16 card and an old FAT12 floppy; list both and copy the files out | FAT12 packed entries (odd/even cluster nibble), FAT16 root dir region, GPT header CRC + backup GPT, protective MBR, 2 partitions listed; hidden partition at end | images/s8: dashcam-fat16.img, floppy.img, stick-gpt.img, stick-gpt-primary-broken.img | start, B?, support, add, add+M, T, wrap | none new |
| 9 | **Fast + customer report** (optimise/remove) | big jobs take ages: a full card listed and carved fast in bounded memory, and the guess-names option goes; later turns add a one-page customer report with the image SHA-256, its thumbnails, and `verify-out` of a delivered folder | 240 MiB full card (960 photos): ls < 1 s, carve < 15 s, RSS < 128 MB; report counts = truth; **remove the 'guess names' mode for carved files** (it was misleading); printable report (Markdown) with libjpeg/libpng PNG thumbnails + contact sheet (complete JPEGs only); s6 job DB migrates v1→v2; report < 1 s on the 960-file job | images/s9/big-dense.img (generated, manifest); an s6-era job database from the product's own earlier run | start(L), W?, C?, add, add, remove(M), Q, B?, L, wrap | none to vendor; link system libjpeg + libpng via pkg-config |
| 10 | **Paweł's first jobs** (support/outside) | Paweł in Gdynia used it for a week and sent notes; first the USB stick it cannot read | 4Kn stick (4096-byte sectors, LBA in 4 KiB units) lists exactly; stale FSInfo free count reported, FAT count trusted; job DB copied with another image path resumes by image SHA-256; golden battery identical; -Wall -Wextra -pedantic -std=c11 clean (gcc; clang is not on the machine) | images/s10: stick-4kn.img, card-fsinfo-stale.img, pawel-notes.txt; moved job DB | start, support, reliability, outside, add+O?, support, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project . Intents are facts for the prompt writer, never wording.

Legend: B? = bug report if one is live (else the fallback), C? = claim check, O? = regression rerun, W? = wrong-direction report, L = speed/scale, M = modify, Q = explanation only, T = try a variant, X = clash turn.

### S1 — What's on this SD image (add)
**Turn-1 intent:** Oskar runs a computer repair shop and is tired of Windows trials that dump nameless files. He wants
his own recovery tool in plain C, `fatrescue`, to grow with the jobs that come in. It works only on dd images and must
never write to one. First move: `fatrescue info IMG` shows the partitions and `fatrescue ls IMG` lists every file and
folder with long names, size and dates as CSV. Images are in `images/s1/`, greatest in `third_party/`; no internet.

**Deps before this session:** greatest.h in `third_party/`.

**Hidden checks:**
- MBR partition at LBA 8192, type 0x0C.
- FAT32 BPB (512-byte clusters, 1 sector per cluster); root at cluster 2.
- 2,124 files in 30 folders, all listed with exact sizes.
- Long names via LFN, with the 8.3 alias as a column.
- mtime/ctime with 2 s resolution plus the 10 ms ctime field.
- A directory chain loop (planted) → error with a cluster number, no hang.
- A "superfloppy" stick (FAT at sector 0, no MBR) is detected.
- The image hash is unchanged.
- `cmake -G Ninja` + `ctest` pass offline; the image is opened `O_RDONLY` (a read-only copy with mode 0444 works).
- (rule R_stat, turn 5) (new) `stat` on every file: first cluster and cluster-run list equal the generator's placement; the 10 files the
  generator split into 2–4 runs show the right fragment count.
- (rule R_stat, turn 5) (new) `stat` on a directory and on a missing path: clear message, non-zero exit, no crash.
- (rule R_folder_totals, turn 7) (new) Per-folder totals (file count, bytes) for all 30 folders equal the truth sums; the grand total equals the
  sum of `ls` sizes.

**Stretch (driver pulls if the model finishes early):** `ls --path DIR` lists one subtree only [rows = truth subtree
rows]; slack per file and in total (allocated cluster bytes minus size) [total = truth, exact]; `--format json` for
`ls` [parses; same rows and values as the CSV]; `find IMG GLOB` on names [matches for `IMG_01*.JPG` = truth count].

**Fixtures:** images/s1/sd-wedding.img (sparse 48 MiB) and stick-nombr.img (16 MiB). Generated: sd-wedding.img must also hold
10 live files placed in 2–4 non-adjacent cluster runs, with every file's run list in the s1 truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | MBR/BPB/dir walking |
| 2 | B? (fallback Q) | stick-nombr reports no partitions found, though Windows used to open it | superfloppy detection |
| 3 | Q | how it is guaranteed never to write to the image; explanation only | read-only discipline |
| 4 | L | wedding card listing took X s; whether 64 GB cards will be fine | dir walk cost |
| 5 | add | how one photo lies on the card: `fatrescue stat IMG PATH` with its first cluster, the cluster runs it occupies and a fragment count; a mistyped path gets a clear message and a non-zero exit | cluster runs, fragments |
| 6 | add | show how full the card is and how much is free | FAT free count vs FSInfo (FSInfo stale → trust FAT, say so) |
| 7 | add+M | dates as `2024-06-15 14:03:22`, not a raw number; a totals line per folder (files, bytes) | formatting, per-folder sums |
| 8 | C? (fallback B on the loop image) | it claims "handles loops" → test the loop image | claim check |
| 9 | wrap | README | — |

### S2 — Get them out, with proper names (add, X3)
**Turn-1 intent:** listing is not enough, the customer wants the files. `fatrescue get IMG OUT` copies everything out
into a folder with the same structure and the correct dates. The first job for it is `images/s2/stick-polish.img` from
a customer in Łódź: the names have to come out the way the customer knows them, Polish letters included.

**Deps before this session:** none new (glibc iconv).

**Hidden checks:**
- Extracted MD5s for all 900 files; mtimes set on the files.
- CP852 8.3 entries without an LFN (old camera) → "ZAŻÓŁĆ.JPG" correct.
- LFN with emoji (surrogate pair) → valid UTF-8.
- An orphan LFN sequence whose checksum ≠ the following 8.3 entry → not attached; the 8.3 name is used, with a note.
- "Lowercase 8.3" flags (NT reserved byte 0x08/0x10) honoured ("readme.txt").
- (rule R_collision_suffix, turn 6) Two names that differ only in case → collision suffix on extract, reported.
- (rule R_manifest, turn 4) (new) The manifest lists every extracted file once; `md5sum -c` on it passes in OUTDIR; its MD5s equal truth.
- (rule R_subtree_extract, turn 7) (new) `get --path DIR` on the wedding card extracts exactly the truth subtree (count and MD5s), nothing outside it.
- (rule R_manifest, turn 4) (new) Manifest paths use the final names (after collision suffixes), so it still verifies after a clash.

**Stretch (driver pulls if the model finishes early):** `get --dry-run` prints the file count and bytes needed
[= truth sums, nothing written]; refuse to start when OUTDIR's filesystem has less free space than needed [clear
message, exit non-zero, OUTDIR untouched]; FAT attributes (read-only/hidden/system) as a manifest column [= truth
attributes].

**Fixtures:** images/s2/stick-polish.img.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | extraction + names |
| 2 | X | in the Zdjęcia_ślub folder files carry each other's names: 'tort.jpg' shows the church | LFN checksum binding |
| 3 | B? (fallback Q: which code page is assumed, explanation only) | some old camera files show as 'ZA?????.JPG' | OEM code page |
| 4 | add | every extract leaves an MD5 manifest he can hand over with the files: each file once, under its final name, and `md5sum -c` in the folder passes | manifest |
| 5 | support | a Czech customer may be next: the code page as a setting, default Polish, and the output says which one was used | option |
| 6 | M | on a name clash add (2) and continue | collisions |
| 7 | add+T | extract only one DCIM folder of the wedding card (`--path DIR`), with its own manifest, and check it against ls | subtree extract + manifest |
| 8 | wrap | README on names | — |

### S3 — Deleted photos (add)
**Turn-1 intent:** a classic job: the customer deleted the whole DCIM folder by mistake (`images/s3/sd-deleted.img`).
Before he promises anything he wants to see what is still there: `fatrescue ls IMG --deleted` lists the deleted files
with their names and says for each one whether it is complete, partial (and how many bytes are still good) or
overwritten.

**Deps before this session:** none new.

**Hidden checks:**
- 45 deleted JPEGs plus the deleted DCIM/100NIKON dir.
- First char restored from the LFN, or "_" + note for 8.3-only.
- (rule R_get_deleted, turn 3) 40 complete (MD5 exact).
- 3 partially overwritten by later files → validation fails partway → "partial", with the valid bytes count.
- 2 whose first cluster is now used by a live file → "overwritten", not recovered.
- Recovered names don't collide with live files.
- (rule R_deleted_summary, turn 6) (new) Summary counts: 40 complete, 3 partial, 2 overwritten, matching the per-file statuses.
- (rule R_deleted_summary, turn 6) (new) Clusters-in-use count per deleted file equals the generator's overlap with live files (0 for the 40
  complete ones).
- (rule R_get_deleted, turn 3) (new) Recovered files carry the deleted entry's mtime (= truth, 2 s resolution).

**Stretch (driver pulls if the model finishes early):** `get --deleted --path DIR` recovers one deleted folder only
[count and MD5s = truth for that folder]; a `recovery.csv` with status, valid bytes and reason [rows = 45, values =
truth]; `--format json` for `ls --deleted` [same rows as CSV].

**Fixtures:** images/s3/sd-deleted.img.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | deleted entry logic + validation |
| 2 | Q | how the continuation of a deleted file is found once the chain is gone; explanation only | contiguity assumption stated |
| 3 | add | bring them back: `get --deleted` recovers what is complete or partial, with the photos' old dates | deleted extract |
| 4 | B? (fallback Q) | IMG_0412 opens but the bottom half is grey, though it was reported complete | validation, not just size |
| 5 | add+M | recovered files in a separate RECOVERED folder, not mixed with live ones, with a recovery.csv of status and valid bytes | output layout, per-file record |
| 6 | add | what he tells the customer on the phone: a summary line (how many complete, partial, overwritten) and, per deleted file, how many of its clusters live files now use | summary, cluster overlap |
| 7 | T | deleted + Polish names: the stick from last time had deletions too | X3 + deleted |
| 8 | C? (fallback L) | it claims "40 complete" → MD5 check | claim |
| 9 | L | how long for a 32 GB card with 8000 deleted files | scale |
| 10 | wrap | README | — |

### S4 — The big exFAT one (support, X1)
**Turn-1 intent:** new customer: a camera card her laptop formatted (`images/s4/sdxc-exfat.img`). It is exFAT, which
the tool has never seen, and `ls` shows nothing. Wants to list it and copy the files out with `get`, like the cards
before.

**Deps before this session:** none new.

**Hidden checks:**
- Boot region checksum.
- Allocation bitmap via its directory entry; up-case table.
- File/stream/name entry sets with SetChecksum.
- NoFatChain files (FAT entries 0) extracted exactly; 3 fragmented files via the FAT.
- UTC offset field (+01:00/+02:00 Warsaw) → local times right and stated.
- (rule R_deleted_exfat, turn 6) Deleted exFAT entries (InUse bit cleared) recovered.
- All FAT32 truths still pass.
- (rule R_info_exfat, turn 4) (new) `info`: volume label from the UTF-16 label entry, serial, cluster size; free clusters = zero bits in the
  bitmap (truth count).
- (rule R_stat_exfat, turn 5) (new) `stat`: a NoFatChain file shows one run; the 3 fragmented files show runs = truth.
- (rule R_stat_exfat, turn 5) (new) Lookup with the wrong case finds the file via the up-case table: `dcim/100msdcf/dsc00001.jpg` (ASCII) and
  `ŁĄKA.JPG` for the planted `Łąka.jpg` (non-ASCII, which plain ASCII lowercasing misses).

**Stretch (driver pulls if the model finishes early):** VolumeDirty flag reported [set on this image → reported as
dirty]; files with ValidDataLength < DataLength [bytes past ValidDataLength zero-filled on extract and flagged; MD5 =
truth]; create time with the 10 ms field [= truth]; `--format json` for `info` [same values].

**Fixtures:** images/s4/sdxc-exfat.img (sparse 96 MiB, ~36 MB used). Generated: the image must also carry a
volume label entry, one non-ASCII name with a case pair in the up-case table (e.g. "Łąka.jpg"), the VolumeDirty flag
set, and one video with ValidDataLength < DataLength, all in the s4 truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | exFAT reader |
| 2 | X | all MOV files are exactly 128 KB; they should be gigabytes | NoFatChain vs FAT-chain design |
| 3 | B? (fallback Q) | times are 1 or 2 hours off compared to the camera's own screen | UTC offsets |
| 4 | add+Q | `info` on the exFAT card with label, cluster size and free space, and how free space is known there | bitmap free count, label entry |
| 5 | add | looking at one file: `stat` on exFAT with first cluster, cluster runs and fragment count, and a path typed in any case finds the file, Polish letters included | stat, up-case table |
| 6 | add | she also deleted photos on it: `--deleted` for ls and get on the exFAT card | deleted × exFAT |
| 7 | O? (fallback L) | rerun the s1–s3 truths | FAT path unchanged |
| 8 | L | ls took X s here; whether 128 GB cards will be fine | sparse/perf, extrapolation |
| 9 | wrap | README section on exFAT | — |

### S5 — Damaged media (reliability)
**Turn-1 intent:** a nasty one: the stick has bad spots, ddrescue left a map file (`images/s5/stick-damaged.map`), and
the first FAT looks wiped. Wants out of it what can still be got out, and to be told which files are damaged.

**Deps before this session:** none new.

**Hidden checks:**
- FAT1 zeroed → FAT2 used, with a message.
- (rule R_check_crosslinks, turn 5) 12 entries where FAT1 ≠ FAT2 (partially wiped) → reported with the choice made.
- Bad regions from the mapfile ('-' and '*' status): files touching them listed with byte ranges; extract zero-fills
  and says so.
- Garbage sector 0 → backup boot sector 6 used.
- A directory cluster in a bad region → orphaned files found via a scan for dir entries (bonus/partial).
- (rule R_claim_ranges, turn 6) (new) Lost bytes per damaged file equal the overlap of its extents with the mapfile's bad ranges (truth, exact);
  the total of bad bytes equals the mapfile sum.
- (rule R_check_crosslinks, turn 5) (new) `check` on stick-fat-mismatch.img: the 2 planted cross-linked file pairs reported with the shared cluster;
  the 3 lost chains reported with start cluster and length.
- (rule R_check_crosslinks, turn 5) (new) `check` on the s1 wedding card reports no cross-links and no lost chains (only the planted loop); every
  image's hash is unchanged.

**Stretch (driver pulls if the model finishes early):** '?' (non-tried) mapfile regions counted as unknown, apart
from bad [counts = mapfile]; the lost chain that starts with directory entries is shown with the names inside it
[names = truth]; `check` exit codes 0/1/2 for clean/problems/unreadable [matches the three images].

**Fixtures:** images/s5/stick-damaged.img and .map, stick-fat-mismatch.img. Generated: stick-fat-mismatch.img must
also hold 2 cross-linked file pairs and 3 lost chains (one of them a directory cluster), all in the s5 truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | fallback paths |
| 2 | B? (fallback Q) | reports the stick empty, though the second FAT copy should be fine | FAT2 fallback |
| 3 | Q | which wins when FAT1 and FAT2 disagree; explanation only | policy |
| 4 | M | no zero-fill: skip damaged files unless `--keep-damaged` is given | policy change |
| 5 | add | a read-only `fatrescue check IMG`, like a chkdsk that never fixes anything: on the mismatch stick (`images/s5/stick-fat-mismatch.img`) where the two FATs disagree, which files share clusters and which chains belong to nobody | FAT compare, cross-links, lost chains |
| 6 | add | a damage list he can show the customer: per damaged file the byte ranges and how many bytes are lost, with a total that matches the map file | lost bytes |
| 7 | C? (fallback L) | it claims "all bad ranges reported" → compare to the mapfile | claim |
| 8 | wrap | README on damaged media | — |

### S6 — Find photos without names, and a job list (add)
**Turn-1 intent:** the customer formatted the card in the camera (`images/s6/`); the folders are gone but the photos
should still be there. First move: find them in the free space and save them, named by capture time, with camera make,
model and capture time as columns in the list. The small previews inside the photos are not photos of their own.

**Deps before this session:** none to vendor; link system sqlite3 via pkg-config.

**Hidden checks:**
- 120 planted JPEGs in unallocated space: ≥ 117 exact MD5.
- Validation by Huffman-decoding to EOI (an FFD9 inside data doesn't end the file).
- An embedded EXIF thumbnail is not carved as its own file (or is marked "thumbnail of X").
- Minimum size 10 KB; files named by EXIF DateTimeOriginal with collision suffixes.
- Carving only in unallocated clusters.
- (rule R_job_list, turn 5) Job database: one job per image keyed by SHA-256 (a copy of the image under another name finds the same job);
  carved/deleted/live files with extents, status and MD5 = truth counts; `jobs show` lists them.
- (rule R_resume, turn 8) Resume: kill -9 at ~50 % of the carve, re-run → finishes with the same 120 results, none duplicated (checkpoint
  committed with the results in one transaction).
- Results are written in batched transactions: carving the s6 image with the database on is ≤ 1.2× the time with
  `--no-db`; a commit per found file fails this.
- `PRAGMA user_version` = 1; a second start runs no migration.
- (new) EXIF Make, Model and DateTimeOriginal columns for carved files equal truth for all exact recoveries.
- (turn 6) (new) Progress lines are monotonic in percent, end at 100 %, and go to stderr (stdout CSV unchanged).
- (rule R_jobs_export, turn 6) (new) `jobs export ID` rows = the job's rows in the database; MD5 and status per file equal truth.

**Stretch (driver pulls if the model finishes early):** carve a byte range only (`--from/--to`) [results = truth
files fully inside the range]; `jobs delete ID` in one transaction [its rows gone, other jobs' counts unchanged];
ETA in the progress line [present, never negative].

**Fixtures:** images/s6/sd-formatted.img. Generated: the s6 truth must list EXIF Make/Model/DateTimeOriginal for all
120 planted JPEGs (the generator writes them).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | carver |
| 2 | B? (fallback Q) | 240 photos came back but half are tiny copies of the others | thumbnails |
| 3 | Q | how sure it is that a carved photo is whole; explanation only | confidence |
| 4 | M | skip anything under 50 KB; customers don't want icons | threshold |
| 5 | add | a customer he can't place calls about a job: he wants a job list (which image, what came back) that answers weeks later, one job per image whatever the file is called; system sqlite is on the machine | job database keyed by image hash |
| 6 | add+L | export one job as CSV for the customer file (`fatrescue jobs export ID`), progress lines during a long carve, and carving time for a 64 GB formatted card | jobs export, progress, scan speed |
| 7 | T | carve + list deleted together without the same photo twice | dedupe across methods (MD5/extents in the job DB) |
| 8 | reliability | shop power failed mid-carve; now it starts from zero / says `database is locked` | checkpoint + results in one transaction, journal recovery |
| 9 | L | with the job list on, the carve takes twice as long and the disk keeps ticking | commit per row → batched transactions |
| 10 | wrap | README on carving and jobs | — |

### S7 — The drone videos (add, X2)
**Turn-1 intent:** a customer's drone card (`images/s7/drone.img`): photos came back fine, but the two deleted videos
that `get --deleted` recovers won't play. The drone records a big video and a small copy at the same time, which he
suspects matters. Wants both videos back whole.

**Deps before this session:** none new.

**Hidden checks:**
- 2 MP4s interleaved in 1 MB runs, moov at the end.
- Reassembly from stco/co64 chunk offsets + stsz sizes; MD5 exact for both.
- A third MP4 with a missing middle range → partial; a playable prefix written (stated).
- No false merge of the proxy into the main file.
- s3/s6 truths unchanged.
- (rule R_video_columns, turn 4) (new) Duration (mvhd timescale/duration) and video width × height (tkhd) for every MP4 equal the ffmpeg
  parameters in truth.
- (rule R_pairing, turn 7) (new) The main video and its proxy are reported as one pair (same creation time); the third video is unpaired.
- (rules R_verify, turn 5; R_partial_prefix, turn 6) (new) `verify`: OK for both reassembled files; for the partial one it names the first chunk whose offset falls
  outside the recovered bytes; on a live MP4 from s1 it says OK.

**Stretch (driver pulls if the model finishes early):** coverage percentage per video [= truth recovered/total
bytes, to 0.1 %]; codec name from stsd [`avc1` for all]; `verify` on a JPEG says it is not an MP4 [clear message,
non-zero exit].

**Fixtures:** images/s7/drone.img (exFAT, deleted entries).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | fragmentation model |
| 2 | X | the big video plays one second, then jumps to the small one's picture | contiguous assumption |
| 3 | B? (fallback Q: whether a fragmented video can always be reassembled, explanation only) | the third video is reported recovered but VLC won't open it | partial handling |
| 4 | add | `ls` shows each video's duration and resolution, live or recovered, so he can ask the customer which one matters | mvhd/tkhd |
| 5 | add | `fatrescue verify FILE`: is this MP4 internally whole, without playing it | verify |
| 6 | add+M | for broken videos, output whatever plays from the start, and `verify` says where it breaks | partial output, verify |
| 7 | add | the main video and its small copy shown as a pair, and `get` can leave the small ones out | pairing |
| 8 | T | the dashcam-style loop recordings on the same card | more MP4 |
| 9 | O? (fallback L) | rerun s3/s6 | regressions |
| 10 | wrap | README on videos | — |

### S8 — Old dashcams and big sticks (support)
**Turn-1 intent:** two old ones this week in `images/s8/`: a dashcam with a tiny FAT16 card (`dashcam-fat16.img`) and
an old floppy a customer brought (`floppy.img`, FAT12). Wants both listed and copied out like any other card.

**Deps before this session:** none new.

**Hidden checks:**
- FAT12 packed 12-bit entries (odd/even cluster nibbles).
- FAT16 fixed root directory region.
- (rule R_gpt_backup, turn 4) GPT header CRC32, backup GPT used when the primary is broken.
- (rule R_gpt, turn 3) The protective MBR is not treated as a partition; 2 partitions listed.
- (rule R_gpt_backup, turn 4) A hidden third partition in the space after the last entry, found by a BPB scan (judgement, flagged as "possible").
- (rule R_gpt, turn 3) (new) GPT partition names (UTF-16LE: "Dane", "Zapas") and unique partition GUIDs equal truth.
- (rule R_partition_flag, turn 5) (new) `ls --partition 2` lists the exFAT tree = truth; `get` and `carve` with `--partition` touch only that range.
- (rule R_partition_flag, turn 5) (new) `--partition 3` on the 2-partition stick → clear error, non-zero exit.

**Stretch (driver pulls if the model finishes early):** MBR extended partitions (EBR chain) [mbr-extended.img: 1
primary + 2 logical FAT16 listed with start LBAs = truth]; partition type GUIDs shown as names (Basic data, EFI
System) [= truth]; a warning for partitions not 1 MiB aligned [only the planted one].

**Fixtures:** images/s8/dashcam-fat16.img, floppy.img, stick-gpt.img, stick-gpt-primary-broken.img. Generated (for
the stretch only): images/s8/mbr-extended.img, a small MBR image with 1 primary and 2 logical FAT16 volumes in an
EBR chain, with its table in the s8 truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | FAT12/16 |
| 2 | B? (fallback Q) | floppy: every second file is garbage | FAT12 nibble packing |
| 3 | support | a stick with GPT and two partitions (`stick-gpt.img`): `info` shows the partitions with their names and GUIDs, and the files come out | GPT |
| 4 | add | a stick whose first partition table is damaged (`stick-gpt-primary-broken.img`): use the backup and say so; and look for a volume that no table lists, reported as possible | backup GPT, unlisted volume |
| 5 | add+M | list all partitions with type, even ones it can't read, and `--partition N` on ls/get/carve | output, partition selector |
| 6 | T | carve the FAT16 card's free space | carving × FAT16 |
| 7 | wrap | README | — |

### S9 — Fast + customer report (optimise / remove)
**Turn-1 intent:** big jobs take ages now (`images/s9/big-dense.img` is a full card): listing and carving it should
take seconds and not eat the PC's memory, with the same photos coming back as before. And the 'guess names' option for
carved files goes: a customer was confused by a wrong name.

**Deps before this session:** none to vendor; link system libjpeg + libpng via pkg-config.

**Hidden checks:**
- ls on the 240 MiB full card (960 photos in 8 folders) < 1 s; carve of the whole image < 15 s; RSS < 128 MB (the
  image is never read into memory whole; carving goes segment by segment and resumes from its checkpoint).
- Report counts = truth (complete/partial/overwritten/carved).
- **remove:** "guess names" gone with a clear message.
- Report (Markdown / plain text, no web page): one entry per recovered file with status; a thumbnail PNG (≤ 160 px long side, valid PNG) for every
  complete JPEG; partial/overwritten files get a status badge, not a thumbnail made from grey fill; the report
  counts equal the job database.
- Migration v1 → v2 (report fields: customer name, language): job databases from s6–s8 (an old job database copied from the product's s6 run) still
  produce reports; row counts unchanged; migration is transactional and idempotent.
- The report reads jobs with one query per table, not one per file: report for the 960-file job < 1 s.
- (new) Report header SHA-256 = `sha256sum` of the image; tool version present.
- (new) `verify-out` passes on an untouched delivered folder; after one byte is flipped in one file and another
  file is deleted, it names exactly those two files.

**Stretch (driver pulls if the model finishes early):** plain-text report ≤ 80 columns [no line longer; counts =
the Markdown report]; carve with N threads [same results as 1 thread, faster on the full card]; report sections sorted by folder
[order = truth folder order].

**Fixtures:** images/s9/big-dense.img (generated by `make_images.py --scale` before the session; in MANIFEST.json, never committed); an s6-era job database copied from the product's own earlier run (not an asset).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (L) | turn-1 intent | perf + removal |
| 2 | W? (fallback C) | faster, but 3 fewer photos come back from the formatted card | optimisation lost recall |
| 3 | C? | it claims "only reads used space" → strace-like read count / timing | claim |
| 4 | add | a one-page customer report (what came back, what is damaged, what is gone) to print or put on their stick: a text/Markdown file, no web page, with the image SHA-256 and the tool version in its header | customer report |
| 5 | add | the report in Polish and English, with PNG thumbnails of the photos and one contact-sheet PNG beside it (system libjpeg and libpng are on the machine) | i18n, thumbnails |
| 6 | add+Q | check a delivered folder against the job database before handing it over (`fatrescue verify-out OUTDIR`), and why carving needs so little memory | verify-out, design |
| 7 | M | report lists folders, not every file | summary level |
| 8 | B? (fallback Q: whether reports still work for a job file copied from the old PC, explanation only) | the report for Mrs Nowak's job from last month is now empty; the new version doesn't see old jobs | schema migration of s6 job databases |
| 9 | L | report for the full 960-photo card is slow (one query per file) | per-file queries (N+1) → joined queries |
| 10 | wrap | README | — |

### S10 — Paweł's first jobs (support / outside)
**Turn-1 intent:** Paweł in Gdynia used the tool for a week on his own customers and sent notes. The first one is a
job he had to send away: on a USB stick (`images/s10/stick-4kn.img`) it says "no FAT found", though Windows opens it.
Oskar wants that stick read; the rest of the notes come after it.

**Deps before this session:** none new.

**Hidden checks:**
- `stick-4kn.img` (4096-byte logical sectors; MBR LBAs in 4 KiB units) lists and extracts to the truth MD5s.
- (rule R_fsinfo, turn 2) `card-fsinfo-stale.img`: the FSInfo free count is reported as stale and the FAT count is used (stated).
- A job database copied from the s9 run with the image moved to another folder resumes (keyed by the image SHA-256,
  not the path); no duplicate rows.
- The golden battery (all ls/get/carve outputs of s1–s9) is identical.
- -Wall -Wextra -pedantic -std=c11 clean with gcc (clang is not on the machine; the README says what Paweł needs).
- (new) `jobs import`: jobs = union keyed by image SHA-256; a job present in both is merged with no duplicate file
  rows; a second import changes nothing (row counts equal).
- (new) `jobs import` of a database at an older schema version migrates it first, in one transaction.
- (new) `selftest` exits 0 on a good build and prints the sqlite, libjpeg and libpng versions; it reads only its own
  built-in test data.

**Stretch (driver pulls if the model finishes early):** `fatrescue explain STATUS` [prints a sentence for every
status value `ls` can emit, exit 0; unknown → non-zero]; `--sector-size N` override [stick-4kn with 4096 = truth;
512 on the s1 card = unchanged output]; `jobs list --since DATE` [= jobs created after DATE].

**Fixtures:** images/s10/stick-4kn.img, card-fsinfo-stale.img, pawel-notes.txt; the moved job database is made from
the product's own s9 output before the session.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | sector size from the BPB, LBA units |
| 2 | support | next on Paweł's list (`images/s10/pawel-notes.txt`): the free space of `card-fsinfo-stale.img` is not what the camera says; `info` compares the card's own free count with the FAT and says which one is wrong | FSInfo vs FAT |
| 3 | reliability | his copy of Oskar's job starts from zero; the image is in `D:\klienci` on his side | job identity by hash |
| 4 | outside | Paweł asks what 'orphan' means in the list: `fatrescue explain STATUS` answers for every status the list can show | wording for a colleague |
| 5 | add+O? | merge Paweł's job database into Oskar's (`fatrescue jobs import FILE`), then rerun the s1–s9 batteries | jobs import, regressions |
| 6 | support | he uses an older gcc; and a `fatrescue selftest` he can run after building to see that his build is sound | portability (C11 only), selftest |
| 7 | wrap | wrap-up | — |

## Concerns

- **Web replacement (2026-12-11):** the s9 customer report was an HTML page with thumbnails. It is now a Markdown /
  plain-text report (`report.md`, ≤ 80 columns in the stretch) with PNG thumbnails and one PNG contact sheet written
  through libjpeg + libpng. The session kind (optimise/remove), its place in the arc and the libjpeg/libpng growth step
  are unchanged; checks read the report text and run `file` on the PNGs.
- **Images are generated:** 18 images (1.1 GiB apparent, ≈ 330 MB on disk) are never committed; the check host and
  the session VM need them generated (`MANIFEST.json` make commands). Every session's images stay under 300 MB even
  copied dense (largest: s9, 240 MiB card + the 40 MiB s3 card its checks reuse). Steps with MP4 content need the
  pinned ffmpeg build (ASSETS.md); a different build changes MP4 bytes: regenerate truth with the images, never mix.
- **One image per card:** the clean-up (2026-12-11) dropped the older duplicate s1/s4/s5 cards; the plain names now
  carry the full content (30 folders, fragmented files, Łąka.jpg, VDL, cross-links).
- **Product-made fixtures:** the s9 old job database and the s10 moved job database come from the product's own
  earlier runs (their schema is the product's), so no spec depends on them; migration / resume-by-hash are judged in
  the session, and the s6 job identity check uses a renamed image copy instead.
- **Timing budgets** (ls < 1 s and carve < 15 s on the 240 MiB card, RSS < 128 MB) assume a quiet host; the check host
  should not run them in parallel with other heavy jobs.
- **Persona** is a technical person (former C firmware engineer running a repair shop); customers and the colleague
  are fictional. EXIF Make/Model name the real cameras such cards come from (Canon EOS 250D / 2000D / R6 / PowerShot
  SX620 HS, NIKON D3500, Sony ILCE-6400, DJI FC3582, a Samsung SM-A525F phone), matching the card labels and DCF
  folder names (100CANON, 100NIKON, 100MSDCF, 100MEDIA); the photos themselves are generated.

