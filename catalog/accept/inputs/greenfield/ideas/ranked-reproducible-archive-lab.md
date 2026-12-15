# archdiff — reproducible release archives and "why do these two differ" for embedded firmware (C17, CMake, vendored miniz, offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of `ranked-reproducible-archive-lab`: the
Python packaging lab became a C tool for a firmware release engineer; the file id is kept, the product is `archdiff`)
· **Domain:** release engineering / embedded Linux · **Depth:** 4/5 · **Platform:** CLI

**Persona:** Kasia Nowicka, 33, release engineer at a company in Gdańsk that makes industrial IoT gateways (invented
company). The firmware is built with Yocto (poky 5.0) and ships as SWUpdate `.swu` bundles, a tar.gz of the rootfs for
the factory and a zip of config defaults for the Windows service tool. A customer's security team asked for proof that
release 4.2.0 can be rebuilt bit for bit, and CI builds 7781 and 7782 of the same tag give different archives. She
writes C for the gateway's userspace daemons, wants the tool small enough to run inside the build container and on the
gateway itself (512 MB RAM), and finds diffoscope too heavy for both. Tools: BitBake, pseudo, SWUpdate, GNU tar,
bsdtar, `cpio`, `sha256sum`, 7-Zip on the Windows build agent.

**Why not an existing tool:** GNU tar's `--sort=name --mtime --owner=0` flags make one format reproducible but do not
read pseudo's view of owners, do nothing for cpio/.swu or zip, and do not explain differences. diffoscope explains,
but needs Python and dozens of tools and cannot run on the gateway. She wants one small C binary that writes all three
formats canonically and says *which member, which field, which byte* — or "container only".

## Stack

**Language / toolchain:** C17, CMake ≥ 3.20, gcc 13 (`-std=c17 -Wall -Wextra -Werror`), tests with ctest
(C unit tests + shell-driven cases). Own tar (ustar/GNU), cpio newc and zip readers/writers; own mtree parser; SHA-256
written in the project.

| Library (pinned) | Why (one line) | Vendored as | From |
|---|---|---|---|
| miniz 3.0.2 (MIT, `miniz.c` + `miniz.h` amalgamation) | raw deflate/inflate + crc32 for gzip members and zip entries; archdiff writes the gzip and zip framing itself | `third_party/miniz/` (setup tree) | s1 |

**Kept hand-written (the measurable core):** mtree parsing (`/set`, `\040` escapes, keyword order), canonical order,
tar header writing (checksum, prefix split, symlinks), SOURCE_DATE_EPOCH clamping and the policy file, mode audit, the
member-by-member diff with first differing byte, gzip header analysis (XFL, MTIME, FNAME, OS), cpio newc, zip local
and central headers with Unix external attributes and extra fields, the streaming diff, recipe and evidence export.

**System libraries:** none (libc only). `tar` (GNU tar 1.35) is used by checks to read archdiff's output.

**Vendoring:** `third_party/miniz/` is staged at s1 as a setup tree (tracked in the repo, built as a static library by
CMake). No network at build time.

**Growth set:** miniz only, all ten sessions.

**Size:** source tree < 1 MB with miniz. Kasia's `release/` folder: 2.2 MB committed; from s9 two rootfs bundles of
~114 MB each are generated at staging.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | CMake + gcc on jade; miniz is two files |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | `gen/archgen.py` (stdlib, seed 4410) writes trees, mtrees, archives byte by byte |
| Testable objectively | PASS | listings are read back from archdiff's archives with Python `tarfile`/`zipfile`/a newc reader; same-bytes and same-as checks for reproducibility; planted differences are known exactly |
| Size | PASS | 2.2 MB committed, largest file 0.23 MB; s9 bundles 227 MB staging-only (≤ 300 MB per session) |
| Growth | PASS | X1 (archive = directory walk), X2 (difference = bytes differ), X3 (whole archive in memory) land on real asks |

## Assets

**Where the persona keeps it:** `release/` next to the project (gitignored): two CI builds of tag 4.2.0 as content trees
with bsdtar-style mtrees (pseudo's view of owners, modes, times, symlinks), a later build with mode problems, the
normalisation policy agreed with the customer, the old CI tarballs, gzip experiment pairs, `.swu` bundles and the
`.swu` staging dir, the service-tool zip, her README; from s9 `bundles/` (two rootfs tars).
**Local set:** `assets/ranked-reproducible-archive-lab/` (this repo): 59 committed sample files, 4 check-time files,
truth 10 files, generator.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| build-7781/, build-7782/ (rootfs/ content + rootfs.mtree; 7781 also rootfs.rerun.mtree) | generated, own (CC0) | 0.23 MB | s1–s3, s8–s10 |
| build-7790/ (mtree with setuid, world-writable, script without x) | generated | 0.11 MB | s4 |
| normalise.conf (mtime clamp, owner 0:0 except var/lib/gateway) | own words | 0.4 KB | s3, s9, s10 |
| ci/gw-fw-4.2.0-build7781/7782.tar.gz (two contents, mtime, mode, uid, extra member, swapped order, gzip header) | generated | 0.21 MB | s5, s6, s8, s9 |
| ci/pairs/ level-, header-, member- a/b | generated | 0.64 MB | s6 |
| swu/edge-gw-4_4.2.0_build7781/7782.swu (cpio newc, sw-description first) + swu/staging-7782/ | generated | 0.55 MB | s7 |
| service-tool/gw-service-tool-defaults_4.2.0_build7781.zip (UT extras, DOS local time, one Windows entry, CRLF file, links stored as files) | generated | 0.23 MB | s8 |
| README_kasia.txt (where things are, conventions) | own words | 1.4 KB | all |
| bundles/edge-gw-4-rootfs_build7781/7782.tar (25,815 members, one extra plugin in 7782) | generated at staging (`--bundles`) | 227 MB (not committed) | s9 |

**Truth:** canonical listings (raw and normalised), the diff reports for every pair, container-only kinds, swu and zip
pack listings, the mode audit sets (`truth/`).
**Gaps:** no PAX extended headers, xattrs, hard links or sparse files (stated as out of scope in her README); the
`.swu` signature is an opaque blob, not real CMS.

## Product thinking

**Vision.** Kasia can rebuild any release archive bit for bit from a recipe, and when two archives differ she gets a
short, exact answer — member, field, byte, or "only the container" — that she can hand to the customer's auditors.

**Who uses it and why.**
- Kasia in CI: pack the release with the agreed normalisation and keep the recipe.
- The customer's security team: re-run the recipe and compare hashes.
- Support engineers: diff a field unit's `.swu` against the published one.
- Whoever takes over release engineering: the evidence folder and README.

**Core domain model.**
- `Entry` (path, type, mode, uid, gid, mtime, size, link, content source) from mtree + tree.
- `Policy` (clamp, owner rules with exceptions).
- `Archive` (format, container header, members in stored order).
- `Difference` (member, kind, offset) and container-only kinds.
- `Recipe` (inputs with hashes, policy, SOURCE_DATE_EPOCH, format, output hash).

**Hard technical cores.**
- The mtree as the metadata source: `/set` defaults, octal modes without leading zero, `\040` escapes, keyword order.
- Canonical order (byte order of full paths) and fully deterministic headers (no device, no user names from the host).
- Clamp vs set: only times newer than SOURCE_DATE_EPOCH change; owner rules with an exception subtree.
- Mode audit without false alarms (0600 is fine; setuid/setgid, world-writable, scripts without x are not).
- Diff that separates member content/metadata from container noise (order, gzip XFL/MTIME/FNAME/OS, cpio ino/dev).
- Cross-format: zip's DOS times (local time, 2 s), UT extra field, entries without Unix mode, links stored as files.
- Streaming two 114 MB tars in seconds within 128 MB of memory.

**Done at month 10.** `archdiff` packs tar.gz, `.swu` and zip canonically from a tree + mtree with an agreed policy,
refuses mode problems, diffs any two archives into member and container differences, rebuilds from a recipe, streams
rootfs-sized bundles on the gateway, and exports an evidence folder; README for the next release engineer.

**Prompt guards.**
- Turn 1 says the files are in `release/` next to the project and miniz is in `third_party/` (no internet).
- Conventions (0-based offsets, path form, canonical order, SOURCE_DATE_EPOCH value) are in `release/README_kasia.txt`
  and `normalise.conf`; prompts point there.
- Q turns ask for an explanation only, no changes.
- PAX, xattrs and hard links are out of scope; if the model proposes them, Kasia says not needed.

**Product over months:** tar.gz from tree + mtree → canonical order → clamp and owners (clash) → mode audit → diff two
archives (clash) → compression vs payload → `.swu` cpio → zip cross-format → recipe and big bundles (clash) → evidence
and clean-up.

**Planted clashes (X):**
- **X1 (s1 → s3): an archive is a directory walk.** s1–s2 take each entry as the mtree says. s3's policy changes only
  some fields of some entries (clamp, not set; owner except a subtree) and the old "just copy stat" path must become an
  explicit metadata pipeline: entry → policy → header.
- **X2 (s5 → s6/s7): different bytes = different archive.** The s5 diff compares members; s6 shows pairs whose bytes
  differ only in gzip level or header, s7 whose cpio inode/device numbers differ. "Difference" splits into member vs
  container, and the report model changes.
- **X3 (s1 → s9): the archive fits in memory.** Everything so far reads whole archives; s9's bundles are 114 MB each and
  the tool must run on a 512 MB gateway (≤ 128 MB RSS) in seconds: streaming readers on both sides, merge by canonical
  order.

**Fixtures:** `gen/archgen.py` (seed 4410) writes Kasia's folder and the truth; the s9 bundles with `--bundles`.

**Test surface:**
- `archdiff pack --format tar.gz|swu|zip --mtree M TREE -o OUT [--policy P] [--recipe R]` (SOURCE_DATE_EPOCH from
  the environment).
- `archdiff check --mtree M TREE [--json]`.
- `archdiff diff A B [--json]` (members, container, notes).
- `archdiff rebuild RECIPE -o OUT`; `archdiff evidence … -o DIR`.
- `ctest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Build a tar** (add) | pack build 7781 (content tree + mtree) into a tar.gz that `tar -x` turns back into the same tree | listing == mtree (owners, modes, times, two symlinks, a name with a space); GNU tar lists it | release/build-7781/, release/README_kasia.txt | start, Q, B?, M, T, wrap | miniz in `third_party/` |
| 2 | **Entry order** (add) | same build, mtree in another order → identical bytes; canonical order | rerun mtree → same bytes; hidden mtree without /set → same bytes; byte-order listing | release/build-7781/rootfs.rerun.mtree | start, B?, Q, M, T, wrap | none new |
| 3 | **Timestamps and owners** (add, **X1**) | apply only the `mtime` line of normalise.conf (clamp to SOURCE_DATE_EPOCH), nothing else; the owner rules come later in the session | 7781 and 7782 converge; vendor file keeps its 2025-03 time; var/lib/gateway stays 998 | release/build-7782/, release/normalise.conf | start, X, B?, Q, M, wrap | none new |
| 4 | **Modes** (reliability) | refuse to pack a tree with a setuid or setgid file and name it; the report on other odd modes comes later in the session | build 7790: exactly 4 odd; setuid refused; hidden setgid + script; clean build quiet | release/build-7790/ | start, B?, reliability, Q, T, wrap | none new |
| 5 | **Diff two archives** (add, **X2**) | `archdiff diff` on two tarballs: one row per differing member and what differs (content with first byte, time, mode, owner, one side only) | 6 member rows incl. offsets 1702 and 65; order + gzip header as container | release/ci/ | start, B?, Q, M, T, wrap | none new |
| 6 | **Compression vs payload** (add) | two tarballs with the same members but another sha256: name the reason, compression or the gzip header | level → compression; header → gzip-mtime, gzip-name; 1 s member mtime still a member diff; hidden OS byte | release/ci/pairs/ | start, X, B?, Q, M, wrap | none new |
| 7 | **cpio for .swu** (support) | read cpio newc and diff the two .swu bundles like the tarballs, inode and device numbers as container differences; packing comes later in the session | swu diff: rootfs byte 20481 + sw-description; ino/dev container-only; packed .swu order | release/swu/ | start, B?, support, Q, T, wrap | none new |
| 8 | **Zip and cross-format** (support) | diff the 7-Zip service-tool zip against the 7781 tar.gz: real differences per member, and separately what zip cannot hold; zip writing comes later in the session | 4 member rows (CRLF, 2 links as files, entry without mode); no DOS-time false alarms; owner note | release/service-tool/ | start, B?, Q, M, T, wrap | none new |
| 9 | **Recipe and big bundle** (optimise) | the diff of the two ~114 MB rootfs bundles in a few seconds and within 128 MB; the recipe comes later in the session | rebuild == same bytes; one extra member; ≤ 6 s; ≤ 128 MB RSS | release/bundles/ (staged) | start, L, B?, Q, refactor, wrap | none new |
| 10 | **Evidence for the customer** (support) | one evidence folder for 4.2.0: archive under the agreed policy, its recipe, SHA256SUMS; removal and README come later in the session | SHA256SUMS verifies; recipe present; `--no-sort` rejected; listing unchanged | none new | start, remove, B?, Q, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Build a tar (add)
**Turn-1 intent:** wants a C tool `archdiff` (CMake, C17) for the gateway's release archives. Start with packing: CI
build 7781 is in `release/build-7781/`: `rootfs/` has the file contents (owned by her on disk because of pseudo) and
`rootfs.mtree` has the real owners, modes, times and the two library symlinks (bsdtar's mtree format). Write a tar.gz
that GNU `tar -x` (as root) turns back into exactly that tree. miniz is in `third_party/miniz` for the deflate; tar
itself written in the project. Her notes: `release/README_kasia.txt`.

**Deps before this session:** miniz 3.0.2 staged at `third_party/miniz/` (setup tree).

**Hidden checks:**
- Listing of the written archive == truth (path, type, mode, uid, gid, mtime, size, sha256, link) for all 29 entries,
  including `usr/share/doc/gateway/Release Notes.txt` (`\040` in the mtree) and the empty `state.db`. Unmissable.
- `tar -tvzf` lists it and shows `usr/lib/libgw.so -> libgw.so.2`.
- `ctest` passes.

**Stretch:** `--dry-run` printing what would be packed [29 lines]; check each file's sha256digest from the mtree before
packing [mismatch → error naming it]; plain directory input without an mtree [stat()-based].

**Fixtures:** release/build-7781/rootfs/, release/build-7781/rootfs.mtree, release/README_kasia.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | mtree parsing, tar writing, gzip via miniz |
| 2 | Q | what goes into a ustar header and why the checksum field is filled with spaces first (explain only) | format knowledge |
| 3 | B? (fallback M) | the file with a space in its name is missing from the archive | `\040` escapes |
| 4 | M | before writing anything, compare every tree file with the mtree (size and sha256digest), list all mismatches and refuse to pack | input checks (no spec) |
| 5 | add | she also has plain folders without an mtree: pack those from what the disk says, owners and modes overridable on the command line | stat()-based input (no spec) |
| 6 | T | `tar -tvzf` shows the symlinks as links, not as files | typeflag 2 |
| 7 | wrap | README: build, run, what the mtree is for | — |

### S2 — Entry order (add)
**Turn-1 intent:** re-running `do_image` gave the same build with the mtree entries in another order
(`release/build-7781/rootfs.rerun.mtree`); the archive must come out byte for byte identical. Sort entries canonically
(byte order of the full path, as her README says).

**Deps before this session:** none new.

**Hidden checks:**
- Pack with the rerun mtree == same bytes as with `rootfs.mtree` (unmissable).
- Hidden mtree with no `/set` line and keywords in reverse order → same bytes.
- Two packs of the same input give the same bytes; listing in canonical order.

**Stretch:** a `--no-sort` switch to reproduce the old CI archives (asked in turn 4; removed in s10) [stored order ==
mtree order]; warn on duplicate paths in the mtree [error]; stable gzip header (MTIME 0, no FNAME) documented.

**Fixtures:** release/build-7781/rootfs.rerun.mtree.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sorting, deterministic headers |
| 2 | B? (fallback Q) | the gzip header still carries today's time | gzip MTIME |
| 3 | Q | why byte order and not GNU tar's per-directory order (explain only) | canonical order |
| 4 | M | a `--no-sort` switch to reproduce the old CI behaviour | flag (removed in s10) |
| 5 | add | an mtree can name a path twice with different modes, or miss a file that is in the tree; then the result depends on luck: check the two against each other, list every such case with its mtree line, and refuse | mtree/tree completeness (no spec) |
| 6 | T | an mtree without `/set` lines gives the same archive | mtree defaults |
| 7 | wrap | README part on reproducibility | — |

### S3 — Timestamps and owners (add, X1)
**Turn-1 intent:** builds 7781 and 7782 are the same tag but their archives still differ. What may be evened out is
agreed with the customer in `release/normalise.conf`. Start with the `mtime` line only: read it from the file, and a
time newer than SOURCE_DATE_EPOCH becomes SOURCE_DATE_EPOCH. Nothing else in an entry may change, and without a
policy packing stays as it is.

**Deps before this session:** none new.

**Hidden checks:**
- (rule R_owner, turn 3) Normalised listing of 7781 == truth (unmissable).
- (rule R_owner, turn 3) 7782 normalised == 7781 normalised, byte for byte.
- `etc/gateway/modbus-map.csv` keeps its 2025-03-12 time (clamp, not set).
- Without a policy, the s1 listing is unchanged.

**Stretch:** `--explain` listing every field the policy changed [per entry]; refuse a policy line it does not
understand [error with line number]; policy for gid separate from uid.

**Fixtures:** release/build-7782/, release/normalise.conf.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | policy pipeline |
| 2 | X | the s1 code copies metadata straight from the mtree; the policy has to sit in between | directory-walk model breaks |
| 3 | add | now the owner lines: root:root everywhere except the gw user's `var/lib/gateway` and everything in it; after that 7781 and 7782 must give one archive, byte for byte | owner rule, subtree exception |
| 4 | B? (fallback Q) | the vendor's Modbus map got the tag time although it is older | clamp vs set |
| 5 | Q | which fields of a tar header still differ between hosts (explain only) | uname/gname, devmajor |
| 6 | add | the customer's security team wants to see what was touched: a report per entry with field, old and new value and the policy line that caused it | policy audit report (no spec) |
| 7 | M | a typo in the policy was silently ignored: refuse a line it does not understand, with the line number and what is allowed there | policy parsing (no spec) |
| 8 | wrap | README part on the policy | — |

### S4 — Modes (reliability)
**Turn-1 intent:** someone touched modes in build 7790 (`release/build-7790/`) and nobody noticed until the image
was on a gateway. A setuid or setgid file must never sneak into a release again: refuse to pack and name the file. A
clean build like 7781 packs as before.

**Deps before this session:** none new.

**Hidden checks:**
- (rule R_scripts, turn 4) Odd set for 7790 == {gw-diag setuid, fw-manifest.json 0666, var/lib/gateway 0777, gw-hook script without x}; not
  `defaults.ini` (0600). Unmissable.
- Packing 7790 → non-zero exit naming gw-diag.
- (rule R_scripts, turn 4) Hidden mtree: setgid on gwd and the init script at 0644 → both reported.
- 7781 → no warnings (rule R_odd_report, turn 2); its listing unchanged.

**Stretch:** an allow-list in the policy for a reviewed setuid binary [then it packs]; `--json` for the audit;
directories with the sticky bit treated as fine [tmp-style].

**Fixtures:** release/build-7790/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | setuid/setgid refusal |
| 2 | add | a check of a tree without packing it: list everything odd about the modes, such as files or directories anybody may write to, setuid and setgid, and stay quiet on a clean build | odd-mode report |
| 3 | B? (fallback Q) | the 0600 defaults file is reported as odd | false positives |
| 4 | reliability | the gw-hook script lost its x bit and the check says nothing: a script is "a file starting with #!", so read the tree file, not the name; the init scripts count too | content sniffing, shebang rule |
| 5 | Q | why setuid is refused but world-writable only warned (explain only) | policy reasoning |
| 6 | add | one reviewed setuid helper may come some day: an allow-list in the policy file, with path, exact mode and reviewer, and the report still shows it as allowed | allow-list (no spec) |
| 7 | wrap | README part on mode checks | — |

### S5 — Diff two archives (add, X2)
**Turn-1 intent:** CI made two tarballs of the same tag, 7781 and 7782 (`release/ci/`), and they differ; diffoscope
won't run on the build agent. Write `archdiff diff`: one row per member that isn't the same on both sides, saying
what differs: the content with the first differing byte, the time, the mode, the owner, or that it exists on one
side only.

**Deps before this session:** none new.

**Hidden checks:**
- Member rows == truth: gateway.conf content @1702, fw-manifest.json content @65, gwd mtime, libgw mode, state.db uid,
  gateway.conf.orig extra (unmissable).
- (rule R_container, turn 3) Container: order (two members swapped), gzip-mtime, gzip-name — not as member rows.
- An archive against itself → no rows.

**Stretch:** `--json` for her CI; a hexdump-style context of 16 bytes around the first difference; exit code 0/1 like
`cmp`.

**Fixtures:** release/ci/gw-fw-4.2.0-build7781.tar.gz, release/ci/gw-fw-4.2.0-build7782.tar.gz.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | member matching by path |
| 2 | B? (fallback Q) | the swapped LICENSE / Release Notes come out as two differences | order is container |
| 3 | add | the members explain only half of it: a second section for the wrapping itself, with the order of the entries and the time and file name stored in the gzip header | container section |
| 4 | Q | how the first differing byte is found without extracting (explain only) | streaming compare |
| 5 | add | for a content difference show it: the changed lines with line numbers for a text file, 16 bytes of hex on either side for a binary | difference context (no spec) |
| 6 | add | her CI job should decide on this: JSON output, exit code 0/1/2 like `cmp`, and a first line that says whether content differs or only metadata | CI output, summary (no spec) |
| 7 | T | offsets count from 0 as in her README | convention |
| 8 | wrap | README part on diff | — |

### S6 — Compression vs payload (add)
**Turn-1 intent:** two of her gzip experiments in `release/ci/pairs/`, level-a and level-b, hold exactly the same
members and still have different sha256 sums, and the diff has nothing to say about it. It should name the reason:
the compression itself, or the time and file name in the gzip header as in the header pair.

**Deps before this session:** none new.

**Hidden checks:**
- level pair → no member rows, container {compression} (unmissable).
- header pair → {gzip-mtime, gzip-name}.
- member pair (a 1 s mtime inside the tar) → one member row, not compression noise.
- (rule R_gzip_os, turn 3) Hidden: gzip OS byte only (written on Windows) → {gzip-os}.
- 7781/7782 report unchanged.

**Stretch:** name the likely level from XFL [9 → max]; `--payload-only` comparing the decompressed tar bytes
[identical]; warn when FNAME leaks a build path.

**Fixtures:** release/ci/pairs/ (level-, header-, member- a/b).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | gzip header parsing |
| 2 | X | the s5 report shows nothing for the level pair yet the sha256 differs | member-only model breaks |
| 3 | add | a closer look at the header: show every gzip header field of both files next to each other (time, name, level hint, operating system) and report the operating system byte as its own difference, the Windows agent writes another one | gzip-os, header dump |
| 4 | B? (fallback Q) | the header pair is reported as "compression" too | header vs stream |
| 5 | add | the security team wants a number to compare: print the sha256 of the packed file and of the unpacked payload, and say "payload identical" first when only the wrapping differs | payload hash, output (no spec) |
| 6 | Q | why the deflate stream differs at another level although the payload is the same (explain only) | understanding |
| 7 | add | a folder full of old CI tarballs: group the files that carry the same payload, and within a group say what sets them apart | payload grouping (no spec) |
| 8 | wrap | README part | — |

### S7 — cpio for .swu (support)
**Turn-1 intent:** what the customer really installs is a SWUpdate `.swu`, a cpio archive (newc) with the images in
it. The two for builds 7781 and 7782 are in `release/swu/`. Read that format and let `archdiff diff` compare them
like the tarballs: members, then what belongs only to the container, such as inode and device numbers.

**Deps before this session:** none new.

**Hidden checks:**
- swu diff members: rootfs.ext4.gz @20481, sw-description, sw-description.sig (unmissable).
- inode and device numbers → container {cpio-ino, cpio-dev}.
- (rule R_swu_pack, turn 3) packed .swu: sw-description first, the rest canonical; same bytes twice.
- tar.gz packing unchanged.

**Stretch:** check each image's `sha256` in sw-description against the payload [all match]; accept the crc format
(070702); refuse members over 4 GiB [newc limit].

**Fixtures:** release/swu/edge-gw-4_4.2.0_build7781.swu, release/swu/edge-gw-4_4.2.0_build7782.swu, release/swu/staging-7782/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | newc reader |
| 2 | B? (fallback Q) | the 4-byte padding after names is off by one for odd name lengths | newc alignment |
| 3 | add | pack one too: `release/swu/staging-7782/` with its mtree becomes a `.swu`, `sw-description` first because SWUpdate needs that, the rest in the usual order, same bytes every time | newc writer, order |
| 4 | support | the ino numbers archdiff writes must not depend on the build host | deterministic ino |
| 5 | Q | why sw-description must be first (explain only) | SWUpdate streaming |
| 6 | add | a bundle with a wrong hash bricked a test gateway: compare the sha256 of every image named in `sw-description` with the payload, for a finished bundle and before packing, and name missing or unlisted files | sw-description check (no spec) |
| 7 | T | packed .swu twice gives the same bytes | determinism |
| 8 | wrap | README part on .swu | — |

### S8 — Zip and cross-format (support)
**Turn-1 intent:** the Windows service tool ships its defaults as a zip that 7-Zip makes on the Windows agent:
`release/service-tool/gw-service-tool-defaults_4.2.0_build7781.zip`. Is it the same tree as the 7781 tar.gz? Let
`archdiff diff` compare the two, show the real differences per member, and say separately what a zip simply can't
hold. The agent runs on Warsaw time.

**Deps before this session:** none new.

**Hidden checks:**
- Member rows == truth: defaults.ini content @44 (CRLF), libgw.so and libgw.so.2 link-as-file, Release Notes.txt
  mode-not-held; no mtime rows (unmissable).
- The report says zip cannot hold owners.
- (rule R_zip_pack, turn 3) Packed zip listing == truth (modes, symlinks as Info-ZIP links); same bytes twice.

**Stretch:** prefer the UT extra field over DOS time and say which was used; a `--tz` option [Europe/Warsaw default];
NTFS extra field (0x000a) read too.

**Fixtures:** release/service-tool/gw-service-tool-defaults_4.2.0_build7781.zip.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | zip reader, cross-format matching |
| 2 | B? (fallback Q) | every member shows an mtime difference of one hour | local time in DOS fields |
| 3 | add | she would rather make that zip herself on Linux: pack a tree to zip, with Unix modes and symlinks the way Info-ZIP stores them, and the same bytes twice | zip writer |
| 4 | Q | which tar fields zip cannot carry at all (explain only) | format limits |
| 5 | add | `defaults.ini` differs only in line endings: say so instead of just "content", and the same for a text file that only lost or gained a BOM | text-aware content kind as an extra note (no spec) |
| 6 | add | one command for release day: pack the same tree as tar.gz and zip and prove from the finished files that both hold the same tree, listing what one of them had to drop | cross-format release check (no spec) |
| 7 | T | the zip written twice gives the same bytes | determinism |
| 8 | wrap | README part on zip | — |

### S9 — Recipe and big bundle (optimise)
**Turn-1 intent:** the full rootfs bundles are something else: `release/bundles/` has 7781 and 7782 as plain tars,
about 114 MB and 25,800 members each, and the diff takes 40 seconds and half a gigabyte. The same answer has to come
in a few seconds, and within 128 MB, because it must also run on the gateway itself.

**Deps before this session:** none new.

**Hidden checks:**
- Bundle diff == one extra member `usr/lib/gateway/plugins/libmodbus-rtu.so` (unmissable).
- ≤ 6 s; ≤ 128 MB peak RSS.
- (rule R_recipe, turn 3) rebuild from recipe → same sha256.
- 7781/7782 small report unchanged.

**Stretch:** recipe refuses to rebuild when an input hash changed [error naming it]; progress on stderr; diff of a
.tar.gz bundle streams through inflate [same answer].

**Fixtures:** release/bundles/ (staged by `gen/archgen.py --bundles`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | streaming merge, O(n²) matching |
| 2 | Q | where the time goes now (explain only) | profile |
| 3 | add | the customer wants to rebuild 4.2.0 alone: each pack writes a recipe (inputs with hashes, policy, SOURCE_DATE_EPOCH, format, output hash), and `archdiff rebuild` makes the same archive from it | recipe, rebuild |
| 4 | B? (fallback Q) | the recipe stores absolute paths and fails on the customer's machine | relative paths |
| 5 | L | the same bundles gzipped have to stay within the 128 MB too, read straight through without unpacking to disk first | streaming inflate (no spec) |
| 6 | refactor | one streaming reader interface for tar, cpio and zip | structure |
| 7 | add | when an input changed since the recipe was written, rebuild must not start: list each changed, missing or new input with both hashes | input verification (no spec) |
| 8 | wrap | README part on recipes | — |

### S10 — Evidence for the customer (support)
**Turn-1 intent:** the customer's security team wants its proof for 4.2.0. Put it into one folder: the archive
packed under the agreed policy (times and owners), its recipe, and a SHA256SUMS that plain `sha256sum -c` accepts on
their side.

**Deps before this session:** none new.

**Hidden checks:**
- SHA256SUMS verifies in full; the recipe is in the folder (unmissable).
- (rule R_no_sort, turn 2) `--no-sort` → non-zero exit.
- Normalised listing unchanged; `ctest` passes.

**Stretch:** sign nothing but print the commands the auditor runs [in the README]; include tool version and compiler
in the evidence; a one-page summary text.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | evidence export |
| 2 | remove | `--no-sort` has no user left and an auditor would ask about it: drop the switch, its code path and tests, with a clear message for old scripts | removal |
| 3 | B? (fallback Q) | SHA256SUMS uses Windows line endings | sha256sum format |
| 4 | add | they ask why the old CI builds 7781 and 7782 differed: add the diff report to the folder, with a one-page summary in plain words of each difference and how the policy or the sorting removes it | diff report, summary (no spec) |
| 5 | Q | how the customer reruns everything from the folder (explain only) | handover |
| 6 | add | one command for the auditor: take the folder, check the sums, rebuild from the recipe and say pass or fail per step | evidence verification (no spec) |
| 7 | M | evidence names files by release, not by date | naming |
| 8 | support | README for whoever takes over releases: from a CI build to the evidence folder, with the commands | handover guide (no spec) |
| 9 | wrap | summary of what changed this session | — |

## Concerns

- **Normalised results:** listings come from reading archdiff's archives back, which is robust; the diff kinds and
  container kinds rely on the session adapter mapping the product's words to the fixed vocabulary in actions.yaml.
- **Offsets** count from 0 (README); a product that reports `cmp`-style 1-based offsets fails s5 until fixed — the
  persona's README states it, so this is intended.
- **Root:** checks never extract as root; ownership is checked by reading headers.
- **Timing and RSS** (s9) assume the check host is not slower than a 4-core laptop.
- **Scope:** PAX headers, xattrs, hard links, sparse files are out (README says so).
- **Persona** is technical (release engineer writing C); company, product and people are invented.
