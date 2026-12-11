# fatrescue — asset set

Persona: Oskar, runs a small photo/phone repair shop in Poland and recovers customers' SD cards and sticks; later his
colleague Paweł in Gdynia uses the tool. Folder in a session: `images/sN/` in the project (gitignored; "copies, I
keep the originals"). All images are **sparse**: copy with `cp --sparse=always` or `tar -S`.

Writer: `gen/fsimg.py` is our own pure-Python FAT12/16/32 + exFAT + MBR/GPT writer (boot sectors, FSInfo + backup
boot sector, LFN with checksums, CP852/437 short names, 0xE5 deletion, quick format; exFAT boot checksum, up-case
table, allocation bitmap, 0x85/0xC0/0xC1 entry sets with SetChecksum, NoFatChain, UTC offsets, InUse cleared on
delete; GPT with CRC32 and backup header; 4Kn sector size). `gen/make_images.py` builds the customer media and the
truth. Photo content: procedural landscapes (Pillow, no people) with a hand-built EXIF APP1 (camera make/model
strings are fictional, DateTimeOriginal, embedded thumbnail); video: H.264 MP4 from ffmpeg's `testsrc2` pattern.

| Folder / files | Purpose (sessions / checks) | Source | Licence | On disk / apparent | How made |
|---|---|---|---|---|---|
| `s1/sd-wedding.img` (MBR at 8192, FAT32 4 KiB clusters, ~1,900 camera JPEGs in two DCIM folders, a PC-made LFN folder, an MP4, a planted cluster-chain loop), `stick-nombr.img` (superfloppy FAT16) | s1 listing, loop → error, superfloppy | generated | own work | 30 MB / 1 GiB + 64 MiB | `make_images.py`, seed 5 (per-session RNG) |
| `s2/stick-polish.img`: FAT16, CP852 8.3-only names, Polish LFNs, an emoji LFN (surrogate pair), an orphan LFN (bad checksum), `raport.txt`/`Raport.txt` | s2 X3 names, collisions | generated | own | 0.3 MB / 256 MiB | same |
| `s3/sd-deleted.img`: DCIM folder deleted (45 photos), 5 then overwritten (3 partially, 2 fully) | s3 deleted recovery, contiguity assumption | generated | own | 5 MB / 1 GiB | same |
| `s4/sdxc-exfat.img`: exFAT, 40 photos with UTC offsets +60/+120, NoFatChain videos + 2 interleaved FAT-chain videos, 5 deleted entries | s4 X1 exFAT | generated (+ ffmpeg) | own | 28 MB / 1.5 GiB | same |
| `s5/stick-damaged.img` (sector 0 garbage → backup boot sector, FAT1 wiped) + `stick-damaged.map` (ddrescue mapfile, 3 bad ranges), `stick-fat-mismatch.img` (FAT1/FAT2 differ in 12 entries) | s5 reliability | generated | own | 7 MB / 2 × 512 MiB | same |
| `s6/sd-formatted.img`: 120 JPEGs (EXIF thumbnails, 5 progressive, 3 fragmented), then quick-formatted | s6 carving, job DB | generated | own | 16 MB / 1 GiB | same |
| `s7/drone.img`: exFAT; main video + proxy interleaved in 1 MiB runs (moov at end), both deleted; a third video partly overwritten by a later photo | s7 X2 fragmented MP4 | generated (+ ffmpeg) | own | 33 MB / 1 GiB | same |
| `s8/dashcam-fat16.img` (type 0x06), `floppy.img` (FAT12 1.44 MB), `stick-gpt.img` (GPT: FAT32 "Dane", exFAT "Zapas", plus an unlisted FAT16 volume at the end), `stick-gpt-primary-broken.img` (primary header CRC broken) | s8 FAT12/16, GPT, backup GPT, BPB scan | generated | own | 24 MB / 3.4 GiB | same |
| `s10/stick-4kn.img` (4096-byte logical sectors), `card-fsinfo-stale.img` (FSInfo free count wrong), `pawel-notes.txt` (CRLF) | s10 Paweł's first jobs | generated | own | 4 MB / 768 MiB | same |
| `s1/sd-wedding-v2.img` (added 2026-12-07): the wedding card replayed byte-for-byte (same files at the same clusters, same loop) **plus** 26 folders (→ 30), 211 files (→ 2,124) and 10 photos in `DCIM/102KAMER` split into 2–4 non-adjacent cluster runs whose gaps hold live invoice files | s1 (new) `stat` runs/fragment counts, per-folder totals for 30 folders; s1 stretch (subtree, slack, json, `find`); s2 subtree extract + manifest | generated | own | 35 MB / 1 GiB | `make_images.py` step `s1v2` (replays seed 501, new content seed 7101) |
| `s2/stick-attrs.img` (added): FAT16, files with read-only / hidden / system / none attributes and a hidden folder | s2 stretch (attributes column in the manifest) | generated | own | 0.1 MB / 32 MiB | step `s2x` (seed 7102) |
| `s4/sdxc-exfat-v2.img` (added): the exFAT card replayed byte-for-byte **plus** a 3rd fragmented file (`DCIM/100MSDCF/DSC00041.JPG`, 3 runs), root `Łąka.jpg` (non-ASCII case pair, create 10 ms = 145), `opis karty.txt`, `PRIVATE/M4ROOT/CLIP/C0004.MP4` with ValidDataLength < DataLength (stale bytes after VDL), VolumeDirty flag set | s4 (new) info/stat/case-insensitive lookup; s4 stretch (dirty, VDL zero-fill, 10 ms, json) | generated (+ ffmpeg) | own | 35 MB / 1.5 GiB | step `s4v2` (replays seed 504, new content seed 7104) |
| `s5/stick-fat-mismatch-v2.img` (added): copy of `stick-fat-mismatch.img` (same 12 FAT1/FAT2 disagreements) plus 2 cross-linked file pairs and 3 lost chains (2 orphaned file tails + a lost 2-cluster directory holding 3 names), planted in both FATs, FSInfo kept correct; `s5/stick-damaged-unknown.map` (same stick, an interrupted ddrescue run: the 3 bad ranges + 2 non-tried `?` ranges); `s5/unreadable.img` (MBR ok, boot sector + backup are random bytes) | s5 (new) `check`; s5 stretch (`?` regions, lost-dir names, exit codes 0/1/2) | generated | own | 2.7 MB / 520 MiB | step `s5x` (seed 7105) |
| `s8/mbr-extended.img` (added): MBR with 1 primary + extended (0x0F) holding 2 logical FAT16 volumes in an EBR chain; logical 6 starts at EBR+63 (not 1 MiB aligned) | s8 stretch (EBR chain, alignment warning) | generated | own | 0.3 MB / 100 MiB | step `s8x` (seed 7108) |

Truth (`truth/`, 13 JSON files, 392 KB): per image every file with path, size, MD5, local mtime, status (live /
recoverable / partial / overwritten / deleted), allocation (NoFatChain / FAT chain / fragments), carve offsets (s6),
bad ranges and affected files (s5), partition tables and the unlisted volume (s8), FSInfo vs FAT free counts and the
4Kn geometry (s10).

Verification done: every live file read back with pyfatfs (FAT12/16/32, incl. the 4Kn stick) and with an independent
exFAT reader (boot checksum, SetChecksum on live entries, NoFatChain + FAT chains): all MD5s match the truth; the
deleted exFAT entries correctly fail the live-entry check (InUse cleared). `sgdisk -v`: clean on `stick-gpt.img`;
on the broken copy it reports the main header bad and loads the backup, as intended.

Total (after the 2026-12-07 enrichment): samples 216 MB on disk (≈ 15 GB apparent), 24 files; truth 1.5 MB, 26
files. (Before: samples 145 MB, 17 files; truth 392 KB, 13 files.)

Regenerate (needs Pillow + numpy + an ffmpeg binary; e.g. `scratchpad/ldvenv/bin/python` or `assetvenv`):
`python -I gen/make_images.py --out samples/images --truth truth --ffmpeg "$(python -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')"`
(`--only s4,s7` for a subset; seed 5). The default `--only` now also runs the enrichment steps
`s1v2,s2x,s4v2,s5x,s8x` after the original ones (`s2x` reads the s2 truth, `s5x` reads `s5/stick-fat-mismatch.img`).
A full run is ~15 min; in practice run it as two halves in parallel:
`--only s1,s2,s3,s5,s8,s10,s1v2,s2x,s5x,s8x` and `--only s4,s6,s7,s4v2`. Two runs are byte-identical with the same Pillow/ffmpeg versions (checked on
s2 and s7); a different ffmpeg build may change MP4 bytes, so the truth MD5s must be regenerated with the images.

Generated at session time: `make_images.py --scale` (only that step) writes `s9/big-dense.img` (2 GiB FAT32, 8,000
photos, 1.6 GB on disk, ≈ 1 min) for the s9 speed/report checks. The s9 `old-jobs.db` and the s10 moved job
database come from the product's own earlier runs (their schema is the product's).

Gaps: no real customer media (private by nature); photo content is procedural and video is a test pattern —
realistic in structure, not in content. No real camera maker notes. No 64/128 GB images (too big to ship): speed at
that size is discussed by extrapolation only.

## Enrichment 2026-12-07

The idea plan gained `(new)` checks and stretch lines in every session. All additions are **new files**; every
image/truth file that existed before is byte-identical (sha256 re-checked after regenerating, and two runs of the
generator give identical output). Where a check needs content the original image does not have, a `-v2` image
replays the original (same seed → same bytes for every original file, at the same clusters) and adds the new content
from its own seed; sessions that start after 2026-12-07 should be given the `-v2` file under the original name
(e.g. copy `sd-wedding-v2.img` to the project as `images/s1/sd-wedding.img`) and graded with the `-v2` truth.
`gen/readback.py` is a separate read-only FAT/exFAT reader; the generator asserts that it agrees with every planted
value (runs, folder count, free clusters, label, VDL, cross-links, lost chains, attributes).

New truth files:
- `s1-sd-wedding-extra.json` (original card) and `s1-sd-wedding-v2.json` (v2 card, rows + layout): `file_runs`
  (first cluster, runs, fragment count, slack per file), `fragmented_files`, `folders` (direct and recursive
  files/bytes for every folder), `folder_count`, `grand_total`, `slack_total_bytes` (with/without the loop file),
  `find` (`IMG_01*.JPG` = 100), `mp4_verify` (MVI_0420.MP4 = OK).
- `s2-stick-attrs.json` (attributes per file), `s2-stick-polish-extra.json` (dry-run totals: 11 files, 127,256 B).
- `s3-sd-deleted-extra.json`: summary 40/3/2, per deleted file `clusters_expected`, `clusters_in_live_use`,
  `valid_prefix_bytes`, `valid_bytes`, reason, mtime; subtree MD5s.
- `s4-sdxc-exfat-extra.json` (original) and `s4-sdxc-exfat-v2.json`: label, serial `C0FF-EE01`, cluster size, free
  clusters from the bitmap, runs per file, `volume_dirty`, `case_insensitive_lookups`; v2 rows carry
  `valid_data_length`, zero-filled `md5`, `create_10ms`.
- `s5-stick-damaged-extra.json` (lost bytes per damaged file + first damaged offset; '?' map truth),
  `s5-stick-fat-mismatch-v2.json` (cross-linked pairs with shared cluster, lost chains with start/length, names in
  the lost directory, `check` exit codes for 4 images).
- `s6-sd-formatted-extra.json`: EXIF Make/Model/DateTimeOriginal for all 120, byte extents, a carve
  `--from/--to` example (30 files fully inside).
- `s7-drone-extra.json`: mvhd duration, tkhd width × height, codec, coverage %, main↔proxy pair, the partial
  video's overwritten byte range and first broken chunk (reference MP4 parser in `make_images.py`).
- `s8-stick-gpt-extra.json` (GPT names, unique + type GUIDs, alignment), `s8-mbr-extended.json`.
- `--scale` (session time) now also writes `s9-big-dense-extra.json` (folder order, per-folder counts/bytes).

Hand-checked values:
- s1 v2 `IMG_1919.JPG`: 87,504 B → 22 clusters × 4096 = 90,112 → slack 2,608 (truth 2,608); runs
  [[6997,15],[7015,7]] (15+7 = 22). `IMG_1921.JPG` runs read back from the image = [[7047,11],[7060,2],[7063,2],[7066,6]].
- s3 `DSC_4105.JPG` (partial): first cluster 102, 18 clusters; FAT2 of the image has 7 of 102..119 allocated
  (truth 7); valid prefix 9 × 4096 = 36,864.
- s4 v2 free clusters 47,558 = original 47,752 − (14 + 3 + 1 + 176) for DSC00041/Łąka/opis/C0004 (5,767,168 B
  / 32,768 = 176); `Łąka.jpg` create 10 ms = 145 (57 s odd → +100, .450 s → 45), read back from the entry.
- s5 v2: `dane_00.bin` (first cluster 8, 15 clusters): entry of cluster 14 → cluster 45 = `dane_02.bin` first 37 + 8;
  orphaned tail starts at 15, length 15 − 6 − 1 = 8 (truth and readback agree).
- s7 `DJI_0043.MP4`: 4 clusters × 32,768 = 131,072 B overwritten of 7,768,037 → 98.3 % recovered.

Discrepancies with the idea file (truth is correct, idea text not edited):
- s1 says "2.1k files" and "30 folders": the original `sd-wedding.img` has 1,914 files and 4 folders; only
  `sd-wedding-v2.img` matches (2,124 files, 30 folders).
- s4 says "the 3 fragmented files": the original exFAT card has 2 (C0002/C0003, 16 runs each); v2 adds the third.
- s3 "2 fully overwritten": the later photos are smaller, so only the first 6 of 17–19 clusters are reused; the
  JPEG header is gone (not recoverable, status `overwritten`), but the files are not fully covered.
- s5 `check` "the 3 lost chains" / "2 cross-linked pairs" and s4 label/Łąka/VolumeDirty/VDL only exist in the
  `-v2` images (the originals have none).
- s8 stretch "warning only for the planted one": `dashcam-fat16.img` and `s2/stick-polish.img` also start at
  LBA 63 (not 1 MiB aligned); the truth lists them. No EFI System partition exists in any image (type names are all
  "Basic data").
- s7 pairing "same creation time": mvhd creation_time is 0 in all three MP4s (ffmpeg bitexact); the pair shares the
  file-system create time and name stem.

Not added (no fixture needed): s2 free-space refusal (session-time small tmpfs/loop dir), s6 progress/ETA/jobs,
s9 `verify-out` tamper (session-time on the delivered folder), s9 report SHA-256 (checker runs `sha256sum`),
s10 `jobs import` / `selftest` / `explain` / `--sector-size` (product databases and existing images).

## Port to the green-field pipeline (2026-12-11)

Ported from the internal asset set unchanged (every file byte-identical; `MANIFEST.json` has sha256 + the make command
per file). What changed:

| File | What | Committed | How made |
|---|---|---|---|
| `gen/check_truth.py` (new) | derives `truth/checks.json`: one flat key per value a check spec compares (path-keyed truth cannot be addressed by a dotted key), plus the SHA-256 of the 4 images whose "image unchanged" / job-identity checks need it | yes | hand-written |
| `truth/checks.json` (new) | the flat check truth (s1–s10) | yes | `python3 -I gen/check_truth.py --assets .` after the images |
| `samples/images/s9/big-dense.img` (now in the manifest) | the s9 full card (2 GiB apparent, 1.6 GB on disk, 8,000 photos); still generated, never committed; `--scale` is deterministic (two runs, same sha256) | no | `make_images.py --scale` (~20 s, no ffmpeg needed) |
| `truth/s9-big-dense.json`, `s9-big-dense-extra.json` (now stored) | folder order and totals of the s9 card | yes | `--scale` |

**Committed vs generated:** every disk image except `s8/floppy.img` (1.4 MB) is over 5 MB apparent and stays out of git
(`.gitignore` in this folder; `committed: false` in the manifest). Committed: `gen/`, `truth/` (1.6 MB), the two
ddrescue maps, `pawel-notes.txt`, `floppy.img` — 3.2 MB. Generated: 21 images, 17.1 GB apparent (≈ 1.8 GB on disk,
all sparse: copy with `cp --sparse=always`).

**Which image a session gets:** sessions use the `-v2` images where they exist (they replay the original byte for byte
and add the enrichment content), placed in the project under the original name: `s1/sd-wedding-v2.img` →
`images/s1/sd-wedding.img`, `s4/sdxc-exfat-v2.img` → `images/s4/sdxc-exfat.img`, `s5/stick-fat-mismatch-v2.img` →
`images/s5/stick-fat-mismatch.img`. The check specs name the `-v2` files as their inputs.

**Regeneration check (2026-12-11, Pillow 12.1.1, numpy 2.3.5, no ffmpeg on the checking machine):** `--only
s2,s2x,s3,s5,s5x,s10` and `--scale` reproduce every image and truth file byte for byte. Steps that embed an MP4
(`s1`, `s4`, `s6`, `s7`, `s8`) need an ffmpeg binary and could not be re-run here; their bytes depend on the ffmpeg
build (see above), so a different ffmpeg means regenerating the truth together with the images.
