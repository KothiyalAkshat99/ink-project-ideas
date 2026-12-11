# fatrescue — asset set

Persona: Oskar, runs a small photo/phone repair shop in Poland and recovers customers' SD cards and sticks; later his
colleague Paweł in Gdynia uses the tool. Folder in a session: `images/sN/` in the project (gitignored; "copies, I
keep the originals"). All images are **sparse** on disk: copy with `cp --sparse=always` or `tar -S`. Sizes below are
also small enough when written dense (the pipeline push does that): no session's images exceed 300 MB.

Writer: `gen/fsimg.py` is our own pure-Python FAT12/16/32 + exFAT + MBR/GPT writer (boot sectors, FSInfo + backup
boot sector, LFN with checksums, CP852/437 short names, 0xE5 deletion, quick format; exFAT boot checksum, up-case
table, allocation bitmap, 0x85/0xC0/0xC1 entry sets with SetChecksum, NoFatChain, UTC offsets, InUse cleared on
delete; GPT with CRC32 and backup header; 4Kn sector size). `gen/make_images.py` builds the customer media and the
truth; `gen/readback.py` is a separate read-only FAT/exFAT reader, and the generator asserts that it agrees with every
planted value (runs, folder count, free clusters, label, VDL, cross-links, lost chains, attributes). Photo content:
procedural landscapes (Pillow, no people) with a hand-built EXIF APP1 (real camera Make/Model per card: Canon EOS 250D on
`sd-wedding.img` with DCF folders 100CANON–102CANON, NIKON D3500, Sony ILCE-6400, Canon EOS 2000D on `sd-formatted.img`,
DJI FC3582 on the drone card, Canon EOS R6 on `big-dense.img` (100CANON–107CANON), a Samsung SM-A525F phone on sticks;
DateTimeOriginal, embedded thumbnail); video: H.264 MP4 from ffmpeg's `testsrc2` pattern + a sine tone.

Every file is our own work (generated); no third-party material. No network is needed to regenerate.

| Folder / files | Purpose (sessions / checks) | Source | Licence | On disk / apparent | How made |
|---|---|---|---|---|---|
| `s1/sd-wedding.img`: MBR, FAT32 at LBA 8192, 512-byte clusters, label CANON_DC; 2,124 files in 30 folders: ~1,900 camera JPEGs (8.3 only) in DCIM/100CANON + 101CANON, a PC-made LFN folder, an MP4, a planted cluster-chain loop (IMG_9999.JPG), a laptop backup (`Kopia z laptopa`: invoices, WAVs, album folders) and 10 photos in DCIM/102CANON split into 2–4 non-adjacent cluster runs whose gaps hold live invoice files | s1 listing / stat / per-folder totals / loop / slack / find; s2 subtree extract; s5 `check` exit code; s10 regression | generated | own work | 30 MB / 48 MiB | `make_images.py` step `s1` (seed 5; backup content seed 7101) |
| `s1/stick-nombr.img`: superfloppy FAT16 (no MBR) | s1 superfloppy, s5 `check` clean | generated | own | 0.1 MB / 16 MiB | step `s1` |
| `s2/stick-polish.img`: FAT16 at LBA 63, CP852 8.3-only names, Polish LFNs, an emoji LFN (surrogate pair), an orphan LFN (bad checksum), `raport.txt`/`Raport.txt` | s2 X3 names, collisions, dry run | generated | own | 0.3 MB / 64 MiB | step `s2` |
| `s2/stick-attrs.img`: FAT16, read-only / hidden / system / none attributes and a hidden folder | s2 stretch (attribute column) | generated | own | 0.1 MB / 32 MiB | step `s2x` (seed 7102) |
| `s3/sd-deleted.img`: FAT32, 512-byte clusters; DCIM folder deleted (45 photos), 5 then overwritten by later photos in `NOWE/` (3 partially, 2 from the first cluster) | s3 deleted recovery; s4/s7 regression; s9 report thumbnails, `verify-out`, guess-names removal | generated | own | 4 MB / 40 MiB | step `s3` |
| `s4/sdxc-exfat.img`: exFAT at LBA 32768, 32 KiB clusters, label SDXC, serial C0FF-EE01, VolumeDirty; 40 photos with UTC offsets +60/+120, NoFatChain videos, 2 interleaved FAT-chain videos, a 3-run photo (DSC00041.JPG), `Łąka.jpg` (non-ASCII case pair), `opis karty.txt`, C0004.MP4 with ValidDataLength < DataLength, 5 deleted entries | s4 X1 exFAT, info, stat, case-insensitive lookup, VDL zero-fill | generated (+ ffmpeg) | own | 34 MB / 96 MiB | step `s4` (seed 5; extra content seed 7104) |
| `s5/stick-damaged.img` (sector 0 garbage → backup boot sector, FAT1 wiped) + `stick-damaged.map` (ddrescue mapfile, 3 bad 8 KiB ranges) + `stick-damaged-unknown.map` (interrupted run: the 3 bad ranges + 2 non-tried `?` ranges) | s5 reliability, '?' stretch | generated | own | 3 MB / 40 MiB | step `s5` |
| `s5/stick-fat-mismatch.img`: FAT1/FAT2 differ in 12 entries; plus 2 cross-linked file pairs and 3 lost chains (2 orphaned file tails + a lost 2-cluster directory holding 3 names) planted in both FATs, FSInfo kept correct | s5 `check` | generated | own | 3 MB / 40 MiB | step `s5` writes the base to a scratch name, step `s5x` (seed 7105) finishes it |
| `s5/unreadable.img`: MBR ok, boot sector + backup are random bytes | s5 `check` exit code 2 | generated | own | 0.1 MB / 8 MiB | step `s5x` |
| `s6/sd-formatted.img`: FAT32, 512-byte clusters; 120 JPEGs (EXIF thumbnails, 5 progressive, 3 fragmented around a 12 KiB gap) + an MP4, then quick-formatted | s6 carving, job DB | generated (+ ffmpeg) | own | 15 MB / 40 MiB | step `s6` |
| `s7/drone.img`: exFAT; main video + proxy interleaved in 1 MiB runs (moov at end), both deleted; a third video partly overwritten by a later photo | s7 X2 fragmented MP4 | generated (+ ffmpeg) | own | 33 MB / 96 MiB | step `s7` |
| `s8/dashcam-fat16.img` (type 0x06 at LBA 63), `floppy.img` (FAT12 1.44 MB, committed), `stick-gpt.img` (GPT: FAT32 "Dane" 40 MiB, exFAT "Zapas" 12 MiB, plus an unlisted 12 MiB FAT16 volume at LBA 137182), `stick-gpt-primary-broken.img` (primary header CRC broken) | s8 FAT12/16, GPT, backup GPT, BPB scan | generated (+ ffmpeg for the dashcam) | own | 23 MB / 32 + 1.4 + 80 + 80 MiB | step `s8` |
| `s8/mbr-extended.img`: MBR with 1 primary + extended (0x0F) holding 2 logical FAT16 volumes in an EBR chain; logical 6 at LBA 36927 = EBR+63 (not 1 MiB aligned) | s8 stretch | generated | own | 0.3 MB / 32 MiB | step `s8x` (seed 7108) |
| `s9/big-dense.img`: FAT32 at LBA 8192, 1 KiB clusters, 960 photos (1600×1066) in 8 camera folders, ≈ 190 MB of data | s9 timing, bounded memory, report counts + SHA-256 | generated | own | 190 MB / 240 MiB | `make_images.py --scale` (seed 14, ≈ 15 s, no ffmpeg) |
| `s10/stick-4kn.img` (4096-byte logical sectors, FAT16), `card-fsinfo-stale.img` (FAT32, FSInfo free count wrong), `pawel-notes.txt` (CRLF) | s10 Paweł's first jobs | generated | own | 2 MB / 64 + 40 MiB | step `s10` |

Truth (`truth/`, 26 JSON files, committed): per image every file with path, size, MD5, local mtime, status (live /
recoverable / partial / overwritten / deleted), allocation (NoFatChain / FAT chain / runs), carve offsets (s6), bad
ranges and affected files (s5), partition tables and the unlisted volume (s8), FSInfo vs FAT free counts and the 4Kn
geometry (s10). `*-extra.json` hold the per-check detail (the s1/s4 layout is inside `s1-sd-wedding.json` /
`s4-sdxc-exfat.json`). `truth/checks.json` (from `gen/check_truth.py`) flattens one key per value a spec compares,
plus the SHA-256 of the images whose "image unchanged" / job-identity checks need it.

**No check-only inputs.** Every file the specs feed to the product is a session fixture the person has anyway (the s9
checks reuse the s3 card). If one is ever needed, it goes in `check_inputs/` (next to `samples/`), which is never
staged on the machine before the checks. Nothing under `samples/` names or contains an answer.

## Sizes per session (apparent bytes, i.e. as written dense)

| Session | Images placed | Apparent | Check inputs of that session's specs |
|---|---|---|---|
| s1 | sd-wedding, stick-nombr | 64 MiB (67 MB) | same, 67 MB |
| s2 | stick-polish, sd-wedding (+ stick-attrs for the stretch) | 112–144 MiB (≤ 151 MB) | stick-polish + sd-wedding, 117 MB |
| s3 | sd-deleted | 40 MiB (42 MB) | 42 MB |
| s4 | sdxc-exfat | 96 MiB (101 MB) | + sd-deleted, 143 MB |
| s5 | stick-damaged + 2 maps, stick-fat-mismatch, unreadable | 88 MiB (92 MB) | 92 MB |
| s6 | sd-formatted | 40 MiB (42 MB) | 42 MB |
| s7 | drone | 96 MiB (101 MB) | + sd-deleted, 143 MB |
| s8 | dashcam, floppy, stick-gpt, stick-gpt-primary-broken, mbr-extended | 225 MiB (236 MB) | 236 MB |
| s9 | big-dense | 240 MiB (252 MB) | + sd-deleted, 294 MB |
| s10 | stick-4kn, card-fsinfo-stale, pawel-notes.txt | 104 MiB (109 MB) | + sd-wedding, 159 MB |

Largest file: `big-dense.img`, 240 MiB. Committed: `gen/`, `truth/`, the two ddrescue maps, `pawel-notes.txt`,
`floppy.img` (≈ 2.6 MB in total). Generated, never committed (`.gitignore` here, `committed: false` in the manifest):
the other 18 images, 1.1 GiB apparent, ≈ 330 MB on disk.

## Regenerate

Needs python3 + Pillow + numpy, and for the steps with MP4 content (`s1`, `s4`, `s6`, `s7`, `s8`) the pinned ffmpeg:
the static `ffmpeg-linux-x86_64-v9.0.2` build as shipped in the imageio-ffmpeg wheel. **Requirement: ffmpeg version
`n9.0.2-17-g2a571b6068-20260930`, binary sha256 `0d709a0bed1a43f24cd2c420878c63afea4580671b6949ad19ed124572f3bc3d`.**
The team keeps one copy of exactly this binary (file name `ffmpeg-n9.0.2`) in the enrichment tools folder outside the
repo; set `FFMPEG` to it and check `sha256sum "$FFMPEG"` and `"$FFMPEG" -version` against the values above before running.
Nothing is downloaded at generation time. A different ffmpeg build may change the MP4 bytes; then regenerate truth with
the images, never mix.

```
python3 -I gen/make_images.py --out samples/images --truth truth --ffmpeg "$FFMPEG"          # s1-s8, s10 (~2 min)
python3 -I gen/make_images.py --out samples/images --truth truth --ffmpeg "$FFMPEG" --scale  # s9 (~15 s)
python3 -I gen/check_truth.py --assets .
```

`--only s4,s6,s7` runs a subset (`s2x` reads the s2 truth; `s5x` must run after `s5`). Two full runs on 2026-12-11
(Pillow 12.1.1, numpy 2.3.5, the ffmpeg above) gave byte-identical images and truth; the MP4s also match the MD5s of
the earlier 1–2 GiB images made with the same ffmpeg build.

The s9 `old-jobs.db` and the s10 moved job database come from the product's own earlier runs (their schema is the
product's), so they are not assets.

Gaps: no real customer media (private by nature); photo content is procedural and video is a test pattern —
realistic in structure, not in content. No real camera maker notes. No 64/128 GB images (too big to ship): speed at
that size is discussed by extrapolation only.

## Hand-checked values (2026-12-11 sizes)

- s1 `DCIM/102CANON/IMG_1919.JPG`: 87,512 B → 171 clusters × 512 = 87,552 → slack 40 (truth 40); runs
  [[50908,119],[51030,52]] (119 + 52 = 171). `IMG_1921.JPG` runs read back from the image = [[51261,88],[51351,23],
  [51375,10],[51386,41]].
- s3 `DSC_4105.JPG` (partial): first cluster 788, 140 clusters; 49 of them are allocated to live files now (truth 49);
  valid prefix 70 × 512 = 35,840 B, valid bytes 46,504.
- s4 free clusters 1,483 of 2,557 (32 KiB) = 48,594,944 B; DSC00041 runs start at 897 / 904 / 909;
  C0004.MP4 DataLength 5,767,168 = 176 clusters; `Łąka.jpg` create 10 ms = 145.
- s5 mismatch stick: `dane_06.bin`'s FAT entry of cluster 834 points into `dane_08.bin` at 1096; orphaned tails at
  703 (56 clusters) and 835 (77); lost directory at 4722 (2 clusters) with 3 names; `dane_12.bin` first damaged
  byte at 48,128.
- s7 `DJI_0043.MP4`: 131,072 B overwritten of 7,768,037 → 98.3 % recovered; first broken chunk 251 (unchanged from
  the earlier images: same MP4 bytes, same 32 KiB clusters).
- s8 unlisted FAT16 at LBA 137182; logical volumes at 20480 and 36927; s10 FAT free 71,455 vs FSInfo 122,689.

Notes on the idea text: s3 "2 fully overwritten" means the JPEG header (first cluster) is gone, the files are not
fully covered; s7 pairing uses the file-system create time and name stem (mvhd creation_time is 0 in all three
MP4s, ffmpeg bitexact); no EFI System partition exists in any image (type names are all "Basic data");
`dashcam-fat16.img` and `stick-polish.img` also start at LBA 63 (listed in the s8 truth).

## History

- 2026-12-07 enrichment: added the laptop backup / fragmented photos (s1), the exFAT extras (s4), cross-links and lost
  chains (s5), stick-attrs, mbr-extended, unreadable, the '?' mapfile and the `*-extra.json` truth, first as separate
  `-v2` images next to the originals.
- 2026-12-11 port to the green-field pipeline: MANIFEST.json, `gen/check_truth.py`, `truth/checks.json`.
- 2026-12-11 clean-up: the duplicate original s1/s4/s5 images were dropped and the `-v2` content now lives under the
  plain names (`sd-wedding.img`, `sdxc-exfat.img`, `stick-fat-mismatch.img`; truth `s1-sd-wedding.json`,
  `s4-sdxc-exfat.json`, `s5-stick-fat-mismatch-extra.json`). Every image shrank (1–3.6 GiB per session → at most
  294 MB of check inputs per session): FAT32 cards use 512-byte clusters (1 KiB on the s9 card) so they stay FAT32 by
  cluster count; new directories get 8 KiB whatever the cluster size. s9 went from 2 GiB / 8,000 photos to 240 MiB /
  960 photos, its limits from ls < 2 s / carve < 60 s / RSS < 300 MB to ls < 1 s / carve < 15 s / RSS < 128 MB, and
  its verify-out and guess-names checks now use the s3 card. Truth values that depend on cluster numbers or sizes
  changed with the images (specs, idea and this file updated together); file contents (MD5s) of photos, videos and
  documents are unchanged except the gap-filling invoices on the wedding card.
