# cookhouse — incremental asset cooker for a studio's in-house engine: exact runtime formats, content-addressed team cache, dependency graph, platform variants, Québec and France French strings (C++20, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#25`; replacement row from the audit:
the original navmesh baker is covered by Recast/Detour, so the row became an asset cooker, keeping C++, games,
Montreal and the junior persona; no GPU and no BCn encoding) · **Domain:** game tools / build systems · **Depth:**
4/5 · **Card id:** `cookhouse`

**Persona:** Olivier Gagnon (he), 26, junior tools programmer, 18 months at Studio Brume, a 30-person studio in
Montreal's Mile End with a small office in Québec City (studio and people fictional). The studio's engine reads its
own runtime formats, specified by Mathieu, the senior engine programmer; the cook is a pile of Python scripts that
recook everything and sometimes give different bytes on different machines. Olivier writes clean modern C++ and
likes formats specified to the byte. His weak spots, being junior: he has never had to make output independent of
thread scheduling, he writes files in place ("it's just a cache"), and, a Montrealer who speaks both languages
daily, he thinks of French as one locale.

**Why not an existing tool:** general build systems (Bazel, Ninja, make) don't know assets or the engine's formats;
engine cookers (Unreal's DDC and cook, Godot's import) are tied to their engines; asset pipelines like Bevy's are
Rust and engine-specific. The studio needs its own runtime formats cooked exactly, with its own cache rules.

**How Montreal shapes the product:** Québec's Charter of the French language means games sold in Québec ship complete
French, and QA reads every fr-CA string, so the cooker's previews must show exactly what the engine shows; Québec
(OQLF) typography differs from France's (no space before ; ! ? in Québec usage, a narrow no-break space in the
French publisher's style sheet) and Canadian French collation compares accents from the end of the word; the team
drive cache is shared with the Québec City office, which upgrades later than Montreal.

## Stack

**Language / toolchain:** C++20 with g++ 13, CMake ≥ 3.20 with Ninja, CTest. One executable `cookhouse`, a library
for the cookers, doctest tests. `std::thread` workers (s5). Single-header libraries vendored in `third_party/`.

| Library (pinned) | Why (one line) | From |
|---|---|---|
| doctest 2.4.11 | unit tests | s1 |
| stb_image 2.30 | PNG decoding (public domain / MIT) | s1 |
| picosha2 1.0.1 | SHA-256 for ids and cache keys (MIT) | s1 |

**Kept hand-written (the measurable core):** OBJ reading, every runtime format writer, the mip filter, quantisation,
the cache (keys, entries, verification, atomic writes, v1/v2), the dependency graph and change detection, the worker
pool, string tables, placeholders, plural preview, French typography, collation.

**System libraries:** none. **Size:** build dir ≈ 40 MB, cooked output + cache ≈ 20 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | g++ 13, CMake, Ninja on jade; three vendored headers |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | all generated (meshes, textures, materials, levels, strings) |
| Testable objectively | PASS | formats specified to the byte: a reference cooker gives every id; H2/H4/H5 checked by counts and self-comparison |
| Size | PASS | 2.3 MB committed; two 5 MB check caches regenerate |
| Growth | PASS | meshes/textures → materials/levels/handheld → incremental → strings → threads → torn cache → LOD out → fr-FR → cache v2 → new exporter |

## Assets

**Where the persona keeps it:** `content/` (the studio's source tree), `notes/` (Mathieu's format and cache notes,
mails), `edits/`, `loc_drop_*/`, `exporter/` in the project folder.
**Local set:** `assets/cookhouse/` (see `ASSETS.md`).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| 17 OBJ meshes (incl. a 65,792-vertex terrain), 14 PNG textures | generated | 2.1 MB | s1– |
| 10 materials, 6 levels (Québec City places) | generated | 20 KB | s2– |
| UI string table (en, fr-CA), the loc team's January draft, the March drop with fr-FR and the codex | written | 6 KB | s4, s8 |
| Three edits (material, comment-only material, texture) | generated | 4 KB | s3 |
| The same meshes from the Blender 4 exporter | generated | 40 KB | s10 |
| Notes: formats (two parts), cache v1, auto LOD, strings, French typography, cache v2; mails | written | 30 KB | s1–s10 |
| `check_inputs/`: bad content; a torn v1 cache; the Québec office's v1 cache with a CKH3 entry | generated, never staged | 10 MB (caches not committed) | s1, s6, s9 |
| `truth/` | reference cooker | 0.1 MB | all checks |

## Product thinking

**Vision.** One command turns the content tree into exactly what the engine reads, for every platform, in seconds
after a small edit, identically on every machine and thread count, with a shared cache nobody can poison.

**Who uses it and why.** Olivier; every artist and designer before testing in the engine; the build machine nightly;
Mathieu when a format changes; the loc team for string previews.

**Core domain model.**
- `Asset` (source path, kind), `Platform`, `CookedFile` (bytes, id), `Manifest`.
- `DepGraph` (asset → its inputs), `Stamp` (size, mtime, source hash), `CacheKey`, `CacheEntry` (v1, v2), `Cache`.
- `Mesh`, `Texture` (mip chain), `Material`, `Level`, `StringTable` (locales, placeholders, plural forms),
  `TypographyRule` per locale, `Collator` per locale.
- `Job`, `WorkerPool`, `CookStats`.

**Hard technical cores.** Byte-exact formats; a dependency graph with early cutoff; parallelism that never shows in
the output; atomic, verified cache entries on a shared folder; two cache formats alive at once; locale rules that look
alike and are not.

**Done at month 10.** `cookhouse cook` gives byte-exact outputs for pc and handheld, recooks only what an edit
reaches, runs on all cores with identical results, survives crashes, previews and cooks strings with correct French
for Québec and France, reads old and new cache entries, and accepts the new exporter's files.

**Prompt guards.** Turn 1 of every session names the files and the build commands. Prompts quote what Olivier sees
(an engine crash on load, a stats line, a translator's mail), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s7): auto LODs.** Added for the lead artist; removed when artists author LODs by hand (unused, broken
  silhouettes, double cook time).
- **X2 (s1 → s3): cook everything.** The simple full cook is replaced by a dependency graph that must give the same
  result.
- **X3 (s1 → s6): write the cache file in place.** Fine until a laptop dies mid-write.
- **X4 (s4 → s8): one French.** fr-CA rules are not fr-FR rules.

**Test surface (GUESSES until built):** `cookhouse cook CONTENT --platform pc|handheld --cache DIR --out DIR [-j N]
[--stats]`, `cookhouse inspect FILE.msh [--csv]`, `cookhouse cache verify DIR [--list]`, `cookhouse cache explain
ENTRY`, `cookhouse strings lint|preview|show-cooked|sorted ...`; test hook `COOKHOUSE_KILL_IN_CACHE_WRITE=k`; `ctest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Meshes and textures** (add) | why the studio needs its own cooker; exact MSH1 meshes for pc with the manifest and a small inspect | 31 ids; inspect; odd texture refused | `content/meshes/`, `content/textures/`, `content/cookhouse.ini`, `notes/formats_mesh_texture.md`, `notes/cache_v1.md` | add textures, B 16-bit indices on the terrain, add v1 cache, add texture inspect | doctest, stb_image, picosha2 |
| 2 | **Materials, levels, handheld** (add; X1 planted) | materials and levels for pc, per the format note | 47 + 47 ids; 17 LODs | `content/materials/`, `content/levels/`, `notes/formats_material_level.md`, `notes/auto_lod.md` | add handheld, add LOD, B slot order, add inspect for the new files | none new |
| 3 | **Only what changed** (refactor, **H2**) | dependency graph: recook only what an edit reaches, `--stats` | 5 cooked / ≤ 10 read after a material edit; comment edit 1; texture edit 5; rerun 0; = clean cook | `edits/crate_v2.mat`, `edits/crate_commentaire.mat`, `edits/rust_v2.png` | B stale ids, add early cutoff, add why command, T rust edit and deleted source | none new |
| 4 | **String tables** (add) | cook the string table, one file per locale | lint 3 keys; French zero singular | `content/strings/ui.tsv`, `loc_drop_2026-01/ui.tsv`, `notes/strings.md` | add placeholder lint, add preview with plurals, B 0 vies, Q lint as error | none new |
| 5 | **Eight threads, same bytes** (optimise, **H5**) | worker pool in dependency order | 8 threads = 1 thread (pc, handheld); twice identical | none new | B manifest order, B level before material | none new |
| 6 | **The half-written entry** (reliability, **H4**) | entries appear complete or not at all; damaged ones never served; kill hook and a verify count | kill at 3 and 20 → no damaged entry, correct output; torn cache detected and recooked | `notes/sophie_2026-03-12.txt` | add verify listing, W verify too slow, add cache clean | none new |
| 7 | **Auto LODs out** (remove; X1) | remove LOD | no LOD files; no option | `notes/genevieve_2026-04-28.txt` | O cache entries, wrap | none new |
| 8 | **fr-FR next to fr-CA** (support, **H14**) | the fr-FR locale, with each locale's own typography at cook time | ten strings × 3 locales exact; three codex orders | `loc_drop_2026-03/ui.tsv`, `notes/typographie_fr.md` | add codex order per locale, B doubled spaces, B 10:30, B placeholder touched, add review sheet | none new |
| 9 | **Cache entries v2** (support, **H3**) | v2 entries beside v1; unknown formats a miss | 3 cooked with the Québec v1 cache; CKH3 untouched; new entries CKH2 | `notes/cache_v2.md` | add explain, B v1 rewritten, add v1/v2 usage report | none new |
| 10 | **The new exporter** (reliability) | Blender 4 OBJ quirks | 4 exporter ids | `exporter/*.obj`, `notes/genevieve_2026-05-20.txt` | B negative indices, B vt w | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Meshes and textures (add)
**Turn-1 intent:** the studio's assets are cooked by a pile of Python scripts that recook everything every time and
sometimes give different bytes on different machines, so Olivier is writing `cookhouse`, a C++ cooker that makes
exactly what the engine reads. First step, pc and meshes only: cook `content/meshes/*.obj` into `out/pc/` byte for
byte as the mesh part of Mathieu's note says (`notes/formats_mesh_texture.md`), with the `manifest.tsv` of ids, and
a small `inspect` that prints a cooked mesh's vertex and index counts and its bounds so he can check one by eye.

**Hidden checks:** inspect counts and bounds of four meshes; (rule R_textures, turn 2) 31 ids exact, meshes and
textures; (hunt; rule R_textures, turn 2) non-power-of-two texture refused naming the file; (hunt) a face past the vertex
list.

**Fixtures:** `content/meshes/` (17 OBJ), `content/textures/` (14 PNG), `content/cookhouse.ini`,
`notes/formats_mesh_texture.md`, `notes/cache_v1.md`; check-only `check_inputs/bad/content/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | mesh cooker, manifest, inspect |
| 2 | add | the textures: cook `content/textures/*.png` for pc by the texture part of the same note, into the same manifest; a texture with a wrong size is refused by name | ids, refusals |
| 3 | B? | "the harbour terrain is garbage in the engine" | 32-bit indices |
| 4 | add | the artists should not cook the same file twice: a cache on the team drive (`--cache DIR`) in Mathieu's v1 entry format (`notes/cache_v1.md`) | cache (no spec here; s6 and s9 use the entries) |
| 5 | add | `inspect` for a cooked texture too: the stored mips with their sizes, and one mip written out as a PNG to look at | texture inspect (no spec) |

### S2 — Materials, levels, handheld (add; X1 planted)
**Turn-1 intent:** a level still cannot run from the new cooker's output: it needs its materials and the level file
itself. Cook `content/materials/` and `content/levels/` for pc into the same output and manifest, with the byte
layouts in `notes/formats_material_level.md`.

**Hidden checks:** pc ids for all 47 sources; (rule R_handheld, turn 2) handheld ids for all 47; (rule R_lod, turn 3) LOD ids (or none after s7).

**Fixtures:** `content/materials/` (10), `content/levels/` (6), `notes/formats_material_level.md`, `notes/auto_lod.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | materials + levels | ids |
| 2 | add | the same content for the handheld, the studio's second platform: every mesh, texture, material and level in its handheld layout, side by side with pc | quantisation, half-size mips |
| 3 | add | Geneviève's request (`notes/auto_lod.md`): a first LOD cooked next to every mesh, listed in the manifest | R_lod |
| 4 | B? (fallback Q) | two materials show each other's textures in the engine | slot order |
| 5 | add | inspect reads the new files too: a material with its textures by name, a level with what it places and where, so he can see why a level looks wrong without starting the engine | inspect for MAT1 and LVL1 (no spec) |

### S3 — Only what changed (refactor, H2)
**Turn-1 intent:** artists wait for a full cook after every small edit: it rereads and rehashes everything. Keep a
dependency graph, so that after an edit only the assets it reaches are recooked and unchanged sources are not even
read, with `--stats` (sources read, assets cooked, cache hits) to show it. Geneviève's first edit to try is
`edits/crate_v2.mat`.

**Hard part:** ids flow downstream (a texture's id is in its materials, a material's id in its levels), so an edit
must reach exactly its dependants and stop when a recooked asset is byte-identical (a comment-only edit); change
detection must not read every source; the graph must survive sources added or deleted. Likely failures as Olivier
sees them: levels keep the old material id (stale output that differs from a clean cook); every level recooks after
a comment edit; `--stats` shows all 47 sources read. **Check:** after the crate material edit exactly 5 assets
cooked, ≤ 10 sources read, manifest = clean cook; comment edit cooks 1 (rule R_cutoff, turn 3); rust texture edit cooks 5 with the clean
manifest; a rerun cooks 0.

**Fixtures:** `edits/crate_v2.mat`, `edits/crate_commentaire.mat`, `edits/rust_v2.png`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | graph + stats | H2 |
| 2 | B? (fallback Q) | "quai_03 still has the old crate in the engine" | stale ids |
| 3 | add | Geneviève only changed a comment in the crate material (`edits/crate_commentaire.mat`) and four levels were recooked: when a recooked file comes out with the same bytes, stop there | early cutoff |
| 4 | add | artists ask why their cook took long: a `why` command that says for an asset which changed source pulled it in, along the chain texture, material, level | explain the graph (no spec) |
| 5 | T | the repainted rust texture (`edits/rust_v2.png`), and a source file deleted and added back: the same result as a clean cook | graph survives changes |

### S4 — String tables (add)
**Turn-1 intent:** the writers' strings join the cook: `content/strings/ui.tsv` holds the texts in English and fr-CA,
and the engine wants one cooked table per locale, in the layout `notes/strings.md` gives. They go into the manifest
like every other asset.

**Hidden checks:** (rule R_lint, turn 2) lint keys exact; (rule R_preview, turn 3) three previews; string table ids (before or after s8's typography).

**Fixtures:** `content/strings/ui.tsv`, `loc_drop_2026-01/ui.tsv`, `notes/strings.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | tables + lint | tables |
| 2 | add | the loc team's January draft (`loc_drop_2026-01/ui.tsv`) crashed the game on a placeholder that does not exist in English: a lint that names the key and the placeholder names that differ, and fails the cook | lint |
| 3 | add | QA reads every fr-CA string before a release: a preview that shows one key in one locale with a given number, exactly as the engine will show it | plural forms |
| 4 | B? (fallback T) | "QA: 0 vies restantes is wrong" | French plural |
| 5 | Q | lint as error or warning (explain) | judgement |

### S5 — Eight threads, same bytes (optimise, H5)
**Turn-1 intent:** a full cook of pc and handheld takes too long on one core: a worker pool (`-j N`) for the cook,
with the same files and the same manifest for any N.

**Hard part:** materials need their textures' ids and levels their materials' ids, so jobs must wait on
dependencies; the manifest must not be written in completion order; shared scratch buffers or a shared hasher
corrupt output only under load; the cache must not be written twice for one key. Likely failures as Olivier sees
them: manifest lines in a different order per run; a level with a zero id when its material is still cooking;
rare different bytes on the build machine. **Check:** the out/pc and out/handheld trees (every file's SHA-256) with
8 threads equal 1 thread; two 8-thread cooks identical; ids still exact.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | worker pool | H5 |
| 2 | B? | "the manifest differs between two cooks" | ordering |
| 3 | O? | "incremental stats count wrong with -j" | H2 regression |

### S6 — The half-written entry (reliability, H4)
**Turn-1 intent:** Sophie's mail (`notes/sophie_2026-03-12.txt`): a laptop died mid-cook, and a truncated cache entry
was served to everyone. Entries must only ever appear complete, and a damaged one is never used but cooked again. To
prove it Olivier wants a kill hook that stops the cooker in the middle of writing the k-th entry, and a `cache verify`
that counts the damaged entries afterwards.

**Hard part:** an entry written in place is visible half-written to every other machine; the fix (write to a temp
name in the same folder, then rename) must also handle leftover temp files and two machines writing the same key;
a reader must check length and checksum and fall back to cooking. Likely failures as Olivier sees them: after the
kill the next cook copies a truncated payload; `cache verify` lists leftover temp files as entries; a bad entry is
deleted while another machine reads it. **Check:** kill in the middle of the 3rd and 20th entry writes, then verify
reports 0 damaged entries and the next cook's manifest is exact; the torn team cache's two damaged entries are
reported (rule R_verify_list, turn 2) and recooked.

**Fixtures:** `notes/sophie_2026-03-12.txt`; check-only `check_inputs/cache_torn/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | atomic + verify + hook | H4 |
| 2 | add | the count says two are damaged in the team cache but not which: list each one by its asset with what is wrong (cut short, checksum), so he can tell whose cook it was | listing |
| 3 | W? (fallback L) | "every cook now rehashes the whole cache" | verification cost |
| 4 | add | the team drive fills up: a `cache clean` that removes damaged entries, leftover temp files of dead cooks and entries nobody used for N days, with a dry run first, and safe while a colleague is cooking | clean-up (no spec) |

### S7 — Auto LODs out (remove; X1)
**Turn-1 intent:** Geneviève's mail (`notes/genevieve_2026-04-28.txt`): remove auto LODs, the option and their cache
entries.

**Hidden checks:** no LOD files; no LOD option in help.

**Fixtures:** `notes/genevieve_2026-04-28.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove | removal |
| 2 | O? | "mesh cooks now miss the cache" | keys |

### S8 — fr-FR next to fr-CA (support, H14)
**Turn-1 intent:** the European publisher wants French too: the March drop (`loc_drop_2026-03/ui.tsv`) adds an fr-FR
column, and France does not space its punctuation the way Québec does. Cook the third locale and apply each locale's
spacing and quotation marks at cook time, as in the typography part of `notes/typographie_fr.md`.

**Hard part:** the two French locales differ (fr-FR narrow no-break space before ; ! ?, fr-CA none; no-break space
before : in both; guillemets per locale), the translators already typed some spaces, runs like ?! take one space,
10:30 and text inside placeholders and tags are left alone; collation needs primary/secondary/tertiary levels and
Canadian French compares accents from the end. Likely failures as Olivier sees them: fr-CA QA flags "Quitter ?" with
a France space; doubled spaces "Quitter  ?"; "10 : 30"; a placeholder's inner text changed; the codex in code-point
order (Œuvre after quais) or the same order for both French locales. **Check:** cooked text of ten test strings in
three locales exactly (spaces written as <NBSP>/<NNBSP>); the three codex orders
exactly (rule R_codex, turn 2).

**Fixtures:** `loc_drop_2026-03/ui.tsv`, `notes/typographie_fr.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | typography per locale | H14 |
| 2 | add | the codex menu comes out in code-point order: cook its sorted key list per locale, following the sorting part of the note | orders |
| 3 | B? | "Ouah !!! has three spaces in fr-FR" | runs |
| 4 | add | the publisher's reviewer wants to check the French without the game: a review sheet with every key, the text as typed, and the cooked fr-CA and fr-FR side by side, with the invisible spaces made visible and the lines where the two differ marked | review export (no spec) |

### S9 — Cache entries v2 (support, H3)
**Turn-1 intent:** the Québec City office still runs the old cookhouse on the same team drive while Mathieu wants a
richer entry format. Write new entries in his v2 layout (`notes/cache_v2.md`) under `v2/`; keep using the v1 entries
that are there without rewriting them, and treat a file of an unknown kind as a miss and leave it alone.

**Hard part:** two formats live in one shared folder: lookup order (v2, then v1), no rewrite of v1 entries, verification
for both, and an unknown format that must be neither trusted nor deleted. Likely failures as Olivier sees them: the
Québec cache ignored (everything recooked); v1 entries "upgraded" in place and the old cookhouse breaks; the CKH3 file
overwritten or served. **Check:** cooking with the Québec v1 cache cooks 3 assets (barrel's CKH3 and the two string
tables) and gives the exact manifest; the CKH3 file is unchanged; a fresh cache contains CKH2 entries and no CKH1.

**Fixtures:** `notes/cache_v2.md`; check-only `check_inputs/cache_v1_quebec/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | v2 + v1 read | H3 |
| 2 | add | Mathieu wants to see what an entry is: `cache explain` on an entry, v1 or v2, prints its kind, platform, source and dependencies, or says what the old format cannot tell | R_explain |
| 3 | B? | "Québec says their cookhouse can't read the cache any more" | no rewrite |
| 4 | add | when can v1 go? After a cook, and for the whole team drive, show how many hits came from v1 and from v2, how many entries and bytes each still holds, and when a v1 entry was last used | cache report (no spec) |

### S10 — The new exporter (reliability)
**Turn-1 intent:** Geneviève's mail (`notes/genevieve_2026-05-20.txt`): Blender 4 exporter files in `exporter/`
(CRLF, negative indices, quads and five-sided faces, vt with three numbers, l records, o/s/usemtl, end-of-line comments,
v//vn corners).

**Hidden checks:** the four exporter files' ids (three equal the originals).

**Fixtures:** `exporter/crate.obj`, `exporter/barrel.obj`, `exporter/rock_03.obj`, `exporter/barrel_novt.obj`,
`notes/genevieve_2026-05-20.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | exporter quirks | ids |
| 2 | B? | "barrel_novt has random UVs" | missing vt |

## Concerns

- **Byte-exact formats:** strict by design (the engine reads them); the notes leave no free choice (orders,
  rounding, padding). Float parsing is made unambiguous by four-decimal inputs checked in the generator.
- **H2 counters:** "assets cooked" and "sources read" are the product's own counters; the bounds (exact cooked counts,
  ≤ 10 reads) follow the dependency graph, not an implementation.
- **H4 hook:** the kill happens inside an entry write; any atomic scheme (temp + rename, write then publish) passes.
- **Removal (s7):** `s2.lod` accepts the LOD list or none.
- **Strings after s8:** `s4.manifest` accepts the string tables with or without typography.
