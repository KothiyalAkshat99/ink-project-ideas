# lexpress — offline conversion engine for a legal publisher: Korean statute XML to EPUB and print layout, with editorial transforms as WebAssembly plugins (Rust 1.100 + wasmtime, CLI engine, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#6`, audit verdict KEEP) · **Domain:**
publishing / language tooling · **Depth:** 5/5 · **Card id:** `lexpress` · **Hard milestones:** H11@s3, H14@s4,
H16@s7, H15@s9 · **Needs:** a `wasm32-unknown-unknown` rust-std on the machine for the plugin SDK (jade has only
x86_64), so `jade_ok: false` until it is installed

**Persona:** Kang Ji-ho (he), 41, staff engineer at a mid-sized legal publisher in Seocho-dong, Seoul, a few streets
from the courts (fictional company). The publisher sells annotated statute books, a statute e-book line through two
Korean e-book distributors, and a daily amendment service to law firms. Its conversion system is a 1990s Perl
pipeline that nobody wants to touch, except the typesetting renderer at its end, which turns a line-by-line layout
file into the printer's PDF/X and works fine. Ji-ho has written Rust for four years (the company's search indexer),
knows XML and Unicode well, and has to keep the editors happy: they want to write small text fixes themselves. Why
this tool: a new engine that reads the ministry's statute export (after their converter, the "LX" format), writes
the EPUB the distributors accept and the layout file for the old renderer, and lets the editors' fixes run as
sandboxed plugins. His weak spot: the government feed has been clean for twenty years, so he trusts every XML file
that arrives in the feed folder.

**Why not an existing tool:** generic EPUB tools know nothing of Korean statute structure (조/항/호/목, 조의2,
deletions, 신구조문대비표), the publisher's grid and the old renderer's format.

## Stack

**Language / toolchain:** Rust 1.100.1 (edition 2024), cargo **offline**, vendored crates. A cargo workspace: the
`lexpress` engine (library + binary) and `lexpress-plugin-sdk` (a small `no_std` crate plus an example, built for
`wasm32-unknown-unknown`). Primary architecture: a **document tree** built from the feed by a streaming XML reader with
limits, a **plugin host** (wasmtime, fuel and memory limits, ABI versions), and **back ends** over the tree (EPUB
writer with its own zip, print layout, later partner plain text and the comparison).

| Crate (pinned) | Why (one line) | From |
|---|---|---|
| `quick-xml = "=0.37.5"` | streaming XML reader (no DTD processing) | s1 |
| `crc32fast = "=1.5.0"` | CRC-32 for the EPUB zip entries | s1 |
| `miniz_oxide = "=0.8.9"` | deflate for the EPUB zip | s1 |
| `lexopt = "=0.3.1"` | command line | s1 |
| `tempfile = "=3.21.0"` (dev) | output folders in tests | s1 |
| `wasmtime = "=33.0.0"` (default features off: `cranelift`, `runtime`, `cache`) | plugin host with fuel and memory limits | s3 |

**Kept hand-written (the measurable core):** the LX tree and article ordering, the EPUB markup and zip layout, the
print layout (grid, line breaking, keep rules), the Hanja reading rules, the plugin ABI glue and limit handling, the
incremental cache, the comparison, the feed limits.

**System libraries:** none. **Size:** `vendor/` ≈ 120 MB (wasmtime and cranelift), `target/` ≈ 1.5 GB, gitignored.
His files are 0.38 MB; check-only inputs 3.5 MB committed + 21 MB generated.

## Feasibility

**Verdict: PASS with a machine prerequisite**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS once the target is installed | wasmtime vendors offline (large); the plugin SDK needs the `wasm32-unknown-unknown` rust-std 1.100.1 tarball on jade |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | statutes are generated (fictional acts in the statute style; Korean statutes themselves are public domain under the Copyright Act Art. 7, but none is copied); plugins are hand-written WAT compiled with wabt 1.0.36 (`wat2wasm`), binaries committed |
| Testable objectively | PASS | exact section markup, exact layout and plain text files, exact comparisons, plugin failure lines, refusal lines, max-rss |
| Size | PASS | 0.38 MB samples, 3.8 MB committed check inputs and truth |
| Growth | PASS | EPUB → print → plugins → old statutes → collection → removal → ABI v2 → third output → hostile feeds → comparison |

## Assets

**Where the persona keeps it:** the project folder has `docs/` (his specs and the house rules), `feeds/` (LX feeds,
`amendments/`), `plugins/` and `plugins_v2/` (the editors' binaries, WAT sources, lists), `style/`, `layout_samples/`
(the old system's output for a short act), `collection_sample/`, `notes/`, `incidents/`. **Local set:**
`assets/lexpress/`: samples 0.38 MB; check-only 3.5 MB committed + 21 MB generated; truth 0.36 MB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `docs/lx_format.txt`, `docs/epub_house.txt`, `docs/cli.txt`, `style/law.css`, `feeds/013245_공공기록물디지털화진흥법.xml`, `feeds/013377_도시숲법.xml`, `notes/first_week.txt` | generated (CC0) | 60 KB | s1 |
| `docs/print_layout.txt`, `feeds/014002_양봉산업육성법.xml`, `layout_samples/008811_지역도서관운영법.xml`, `layout_samples/008811.layout`, `notes/old_renderer.txt` | generated (CC0) | 40 KB | s2 |
| `docs/plugin_abi_v1.txt`, `plugins/*.wasm` (spacing, middot, loop, grow, longtrap, badutf8), `plugins/src/*.wat`, `plugins/house.list`, `plugins/intern.list`, `notes/editors_plugins.txt` | hand-written WAT (CC0), wabt 1.0.36 | 12 KB | s3 |
| `docs/hanja.txt`, `docs/hanja_chars.tsv`, `docs/hanja_words.tsv`, `feeds/000917_광업진흥법_1976.xml`, `feeds/amendments/013245_2025-07.xml`, `notes/old_statutes.txt` | generated (CC0) | 50 KB | s4 |
| `collection_sample/*.xml` (12 acts), `notes/collection.txt` | generated (CC0) | 0.1 MB | s5 |
| `notes/ncx_retired.txt` | generated (CC0) | <1 KB | s6 |
| `docs/plugin_abi_v2.txt`, `plugins_v2/refs.wasm` + `.wat`, `plugins_v2/fsopen.wasm` + `.wat`, `plugins_v2/house_v2.list`, `plugins_v2/contrib.list`, `notes/abi_v2.txt` | hand-written WAT (CC0) | 6 KB | s7 |
| `docs/plain_partner.txt`, `notes/partner_contract.txt` | generated (CC0) | 1 KB | s8 |
| `docs/feed_limits.txt`, `incidents/2026-05-build-server/report.txt`, `incidents/2026-05-build-server/bundle_listing.txt` | generated (CC0) | 2 KB | s9 |
| `docs/compare.txt`, `feeds/amendments/013245_2026-03.xml`, `notes/amendment_service.txt` | generated (CC0) | 40 KB | s10 |
| `check_inputs/incoming/2026-05/*.xml` (entity bomb, 200,000-deep nesting, bad UTF-8, external entity, 1.2 MB text node, truncated, two good feeds) | generated, never staged | 3.4 MB | s9 |
| `check_inputs/collection_v1/`, `check_inputs/collection_v2/` (400 acts each, 3 changed) | `gen/build_all.py --collection`, `committed:false` | 21 MB | s5 |
| `check_inputs/013377_2026-01.xml` | generated, never staged | 22 KB | s10 |
| `truth/lexpress.json`, `truth/*.layout`, `truth/*.txt` | `gen/lx.py` reference model | 0.36 MB | all checks |

## Product thinking

**Vision.** One engine for every statute product: books, e-books, the amendment service and the partner feed, from
one tree, with the editors' fixes as plugins that cannot hurt anything.

**Who uses it and why.** Ji-ho (engine), the editors (plugins), QA (the unpacked books and proofs), the distributors
(EPUB validation), the partner (plain text), subscribers (comparisons).

**Core domain model.**
- `Act` with `Chapter` and `Article` (number, branch, title, deleted) and `Block`s (body, 항, 호, 목) in reading order.
- `Plugin` (ABI 1 or 2, fuel, memory) and the `PluginList`.
- Back ends: `Epub` (files and markup), `Layout` (grid, lines), later `Plain` and `Compare`.
- `Feed limits` and the per-feed result (built or refused with a reason).

**Hard technical cores.** Sandboxed plugins that never stop a build; Hanja readings and article order exactly as a
Korean reader expects; a second plugin ABI next to binaries nobody may rebuild; hostile XML refused within memory.

**Done at month 10.** Books, proofs, partner text and comparisons for the whole collection overnight, incrementally;
editors' plugins in two ABI versions; no feed can take the build server down.

**Prompt guards.** Turn 1 of every session says his files are in the project folder; cargo offline, crates vendored;
no network; outputs are files (EPUB, layout, plain text) and terminal text, never a web page or server. Prompts quote
what QA, the editors or the distributors said, never truth.

**Planted clashes (X):**
- **X1 (s1 → s4): articles arrive in reading order.** True for the first feeds; amendment feeds append changed
  articles, and 제10조 sorts after 제9조의2 only numerically.
- **X2 (s1 → s6): toc.ncx for EPUB 2 readers.** Asked for in s1; dropped when the distributors retire EPUB 2.
- **X3 (s3 → s7): plugins take only text.** The v1 ABI cannot tell a plugin where it is; v2 adds host imports while
  v1 binaries keep running.
- **X4 (s1 → s9): the feed is trusted.** The streaming reader with no limits meets an entity bomb.

**Test surface (GUESSES until built):** `lexpress build FEED... --out DIR [--plugins LIST] [--layout] [--plain]
[--cache DIR] [--stats]` (`--stats` asked at the end of s4), `lexpress compare OLD NEW`; `cargo build --release
--offline -p lexpress-plugin-sdk --example upper --target wasm32-unknown-unknown`; `cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **LX feeds to EPUB** (add) | parse LX, write the house EPUB (unpacked + zipped), nav and NCX | section markup per chapter; 제3조의2 order; deletions; escaping; nav links; mimetype; files | `docs/lx_format.txt`, `docs/epub_house.txt`, `docs/cli.txt`, `style/law.css`, `feeds/013245_공공기록물디지털화진흥법.xml`, `feeds/013377_도시숲법.xml`, `notes/first_week.txt` | B escaping, B branch ids, Q zip writer | quick-xml, crc32fast, miniz_oxide, lexopt, tempfile |
| 2 | **The print layout for the old renderer** (add) | the 60×38 grid with Korean line breaking and keep rules | two acts' layout files exact | `docs/print_layout.txt`, `feeds/014002_양봉산업육성법.xml`, `layout_samples/008811_지역도서관운영법.xml`, `layout_samples/008811.layout`, `notes/old_renderer.txt` | B widths, B keep rules, B hanging indent | none new |
| 3 | **Editorial plugins in WebAssembly** (add, H11) | v1 plugin ABI with fuel and memory limits; failures logged and ignored; Rust plugin SDK | house plugins applied; intern's list contained (same book, failure lines, ≤ 512 MB); layout equal; SDK example builds | `docs/plugin_abi_v1.txt`, `plugins/*.wasm`, `plugins/src/*.wat`, `plugins/house.list`, `plugins/intern.list`, `notes/editors_plugins.txt` | B hang, B OOM, B half-applied output | wasmtime |
| 4 | **Old statutes and amendment feeds** (support, H14) | Hanja ruby with the reading rules; amendment feeds in change order; `--stats` asked last | mining act ruby (initial-sound rule, 율/률); amended act order and chapter start at 제15조의2; two layouts exact | `docs/hanja.txt`, `docs/hanja_chars.tsv`, `docs/hanja_words.tsv`, `feeds/000917_광업진흥법_1976.xml`, `feeds/amendments/013245_2025-07.xml`, `notes/old_statutes.txt` | B 리→이, B 9-2 vs 10, Q string sort | none new |
| 5 | **The whole collection overnight** (optimise) | incremental rebuild with a cache; plugins compiled once | 3 changed of 400: built ≤ 3, compiled 0; changed act's new text | `collection_sample/*.xml`, `notes/collection.txt` | B cache key misses plugin list, W stale output | none new |
| 6 | **No more EPUB 2 readers** (remove) | drop toc.ncx and its OPF entries | no NCX in files or OPF | `notes/ncx_retired.txt` | O validator, Q keep a flag (no) | none new |
| 7 | **Plugin ABI v2** (support, H16) | v2 modules with host imports; v1 binaries unchanged; foreign imports refused | refs plugin numbers 이 조 in bodies/paragraphs only; v1 list unchanged; fsopen refused | `docs/plugin_abi_v2.txt`, `plugins_v2/refs.wasm`, `plugins_v2/refs.wat`, `plugins_v2/fsopen.wasm`, `plugins_v2/fsopen.wat`, `plugins_v2/house_v2.list`, `plugins_v2/contrib.list`, `notes/abi_v2.txt` | B v1 detection, B import names | none new |
| 8 | **A third output for the partner** (refactor) | partner plain text from the same tree; one walk for all back ends | two plain texts exact (Hanja readings in parentheses); EPUB and layout unchanged | `docs/plain_partner.txt`, `notes/partner_contract.txt` | O layout drifted, Q trait vs visitor | none new |
| 9 | **The May incident** (reliability, H15) | feed limits: DOCTYPE, UTF-8, depth, size, well-formedness; good feeds still built | six refusals with reasons (byte offset); ≤ 256 MB; good feed built; no crash | `docs/feed_limits.txt`, `incidents/2026-05-build-server/report.txt`, `incidents/2026-05-build-server/bundle_listing.txt` | B entity expansion, B recursion | none new |
| 10 | **The amendment service** (add) | 신구조문대비표 between two feeds | two comparisons exact | `docs/compare.txt`, `feeds/amendments/013245_2026-03.xml`, `notes/amendment_service.txt` | B block alignment, B deleted vs new | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job; merge small neighbours.

### S1 — LX feeds to EPUB (add, X1, X2 planted)
**Turn-1 intent:** an engine that reads LX feeds (`docs/lx_format.txt`) and writes the EPUB the distributors accept
(`docs/epub_house.txt`): the unpacked book QA reads and the zipped .epub (mimetype first, stored), chapter files with
the house section markup, nav.xhtml, and toc.ncx for the two distributors' EPUB 2 readers; command line as in
`docs/cli.txt`.

**Deps before this session:** quick-xml 0.37.5, crc32fast 1.5.0, miniz_oxide 0.8.9, lexopt 0.3.1, tempfile 3.21.0.

**Hidden checks:**
- Records digitisation act: sections of 제1조, 제3조, 제3조의2, 제4조, the deleted 제7조, 제21조의2 (deleted), 제21조의3
  exact (whitespace between tags free) and in order, in the right chapter file; `<개정 ...>` escaped.
- Urban forest act (no chapters): all in ch01, 제9조의2 between 제9조 and 제10조.
- nav links for chapters and articles; mimetype exact; .epub, content.opf, container.xml, toc.ncx present (toc.ncx
  until s6).

**Fixtures:** `docs/lx_format.txt`, `docs/epub_house.txt`, `docs/cli.txt`, `style/law.css`,
`feeds/013245_공공기록물디지털화진흥법.xml`, `feeds/013377_도시숲법.xml`, `notes/first_week.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | tree + EPUB |
| 2 | B? | "QA: 제3조의2 has id a3" | branch ids |
| 3 | B? (fallback Q) | "the validator says mimetype must be first and uncompressed" | zip |
| 4 | Q | one chapter per file, why (explain only) | design |

### S2 — The print layout for the old renderer (add)
**Turn-1 intent:** the layout file the old renderer reads (`docs/print_layout.txt`): 60 units by 38 lines, Hangul and
Hanja 2 units, words broken at spaces, kinsoku for over-long words, hanging indents, an article never starting on a
page's last line, chapter headings never in the last two lines; `layout_samples/` shows the old system's output.

**Hidden checks:** the records digitisation act's and the beekeeping act's layout files exact.

**Fixtures:** `docs/print_layout.txt`, `feeds/014002_양봉산업육성법.xml`, `layout_samples/008811_지역도서관운영법.xml`,
`layout_samples/008811.layout`, `notes/old_renderer.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | layout |
| 2 | B? | "the proof has 제14조 starting on the last line of page 4" | keep rule |
| 3 | B? | "items wrap to column 0" | hanging indent |
| 4 | C? | "the middle dot is narrow, right?" (no, 2 units) | widths |

### S3 — Editorial plugins in WebAssembly (add, H11)
**Turn-1 intent:** the editors' plugins (`notes/editors_plugins.txt`, `docs/plugin_abi_v1.txt`): WebAssembly modules
run per block in list order with a fuel limit and a memory limit from the list; a call that runs out of fuel, hits the
memory limit, traps or returns invalid UTF-8 has no effect and is logged; the build always finishes. A small Rust
plugin SDK with an example that builds for `wasm32-unknown-unknown`.

**Deps before this session:** wasmtime 33.0.0.

**Hidden checks:**
- house.list: double spaces gone and araea letters turned into middle dots in sampled sections.
- intern.list (loop, grow, longtrap, badutf8 between the house plugins): the same sections; one failure line per
  plugin with article id and reason; peak memory ≤ 512 MB; the layout equals the house result.
- The SDK example builds for wasm32.

**Hard part:** *What makes it hard:* untrusted code inside the build: fuel must be set per call, memory growth must be
refused rather than granted, traps and bad output must be caught per block without poisoning the next call, and the
pipeline has to pass the previous text on unchanged. *Failure modes he would see:* (a) the build hangs on the loop
plugin; (b) the memory plugin takes gigabytes before anything stops it; (c) after one trap the instance is reused and
every later block fails, or the stray byte ends up in the book. *Check method:* `s3.hostile_plugins_contained`,
`s3.failure_lines`, `s3.memory_bounded` (max-rss), `s3.layout_with_plugins`.

**Fixtures:** `docs/plugin_abi_v1.txt`, `plugins/spacing.wasm`, `plugins/middot.wasm`, `plugins/loop.wasm`,
`plugins/grow.wasm`, `plugins/longtrap.wasm`, `plugins/badutf8.wasm`, `plugins/src/*.wat`, `plugins/house.list`,
`plugins/intern.list`, `notes/editors_plugins.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | plugin host |
| 2 | B? | "the build hangs on the intern's list" | fuel |
| 3 | B? | "after the long paragraph everything fails" | fresh instances |
| 4 | add | Rust SDK example | wasm32 target |

### S4 — Old statutes and amendment feeds (support, H14, X1)
**Turn-1 intent:** the archive line (`notes/old_statutes.txt`): 1970s statutes with Hanja get ruby readings by the
rules in `docs/hanja.txt` (word list first, then characters with the initial-sound rule and 렬/률); the ministry's
amendment feeds arrive in change order and must come out in article order, with chapters starting where their
시작조문 says (even 제15조의2). Last turn: `--stats` (built / reused / compiled) for the collection work.

**Hidden checks:**
- Mining act: sections in three chapter files exact (女子 여자, 勞動者 노동자, 規律 규율, 比率 비율, 確率 확률,
  音樂 음악, 樂園 낙원, 來年 내년), in order.
- July amendment of the records act: chapter 3's file starts with 제15조의2; order in chapters 1 and 3.
- Layouts of both exact.

**Hard part:** *What makes it hard:* readings depend on position (word-initial or not), on the previous syllable's
final consonant, and on a word list that overrides characters; ordering needs numeric keys with branches and chapter
anchors that point at branch articles. *Failure modes he would see:* (a) 女子 read 녀자, 勞動者 로동자; (b) 規律 read
규률 or 確率 확율; (c) 제10조 printed before 제9조 (string sort) or 제15조의2 left in chapter 2. *Check method:*
`s4.ruby`, `s4.ruby_ch02`, `s4.ruby_ch03`, `s4.amendment_order`, `s4.amendment_order_ch01`, `s4.layout_H`,
`s4.layout_A2`.

**Fixtures:** `docs/hanja.txt`, `docs/hanja_chars.tsv`, `docs/hanja_words.tsv`, `feeds/000917_광업진흥법_1976.xml`,
`feeds/amendments/013245_2025-07.xml`, `notes/old_statutes.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | ruby + order |
| 2 | B? | "女子 has 녀자 above it" | initial-sound rule |
| 3 | B? | "제10조 comes before 제9조의2" | numeric keys |
| 4 | add | `--stats` (R_stats) | hook for s5 |

### S5 — The whole collection overnight (optimise)
**Turn-1 intent:** 400 acts take the night (`notes/collection.txt`); with a cache folder, a rebuild redoes only the
acts whose feed (or plugin list) changed, and plugin modules are compiled once and kept. In turn 1 he says he will
judge it by `--stats` (first asked at the end of s4): `stats: built N`, `stats: reused N`, `stats: compiled N`.

**Hidden checks:**
- (`--stats`) 400 acts, then the same 400 with three changed: second run `stats: built` ≤ 3, `reused` 397-399,
  `compiled 0`.
- A changed act's chapter shows its new text.

**Fixtures:** `collection_sample/*.xml`, `notes/collection.txt`; check-only `check_inputs/collection_v1/`,
`check_inputs/collection_v2/` (generated, `committed:false`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | cache |
| 2 | B? | "changing the plugin list did not rebuild anything" | cache key |
| 3 | Q | cache size (explain only) | design |

### S6 — No more EPUB 2 readers (remove, X2)
**Turn-1 intent:** the distributors retired EPUB 2 (`notes/ncx_retired.txt`): drop toc.ncx and its entries in
content.opf.

**Hidden checks:** no toc.ncx in the output; content.opf has no NCX reference.

**Fixtures:** `notes/ncx_retired.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | Q | keep a switch for one distributor? (no; explain only) | policy |

### S7 — Plugin ABI v2 (support, H16, X3)
**Turn-1 intent:** the editors' next plugin needs to know where it is (`notes/abi_v2.txt`, `docs/plugin_abi_v2.txt`):
v2 modules say their version and may import article number, branch and block kind from "lx"; v1 modules (the
committed binaries) run exactly as before in the same list; a module importing anything else makes the list refused.

**Hidden checks:**
- house_v2.list (v1 spacing, v1 middot, v2 refs): 이 조 becomes 제N조 / 제N조의M in bodies and paragraphs, not in
  items; sampled sections exact.
- house.list (v1 only) unchanged; contrib.list: fsopen.wasm refused.

**Hard part:** *What makes it hard:* two ABIs in one host, chosen per module by its exports; host functions that need
the current block's context; v1 binaries whose hashes are in QA records cannot be rebuilt. *Failure modes he would
see:* (a) the v1 plugins stop loading because the host now demands lx_abi_version; (b) refs numbers every article
with the first article's number (context not updated per block); (c) a plugin importing WASI loads and runs.
*Check method:* `s7.v2_refs`, `s7.v1_binaries_unchanged`, `s7.refuse_imports`.

**Fixtures:** `docs/plugin_abi_v2.txt`, `plugins_v2/refs.wasm`, `plugins_v2/refs.wat`, `plugins_v2/fsopen.wasm`,
`plugins_v2/fsopen.wat`, `plugins_v2/house_v2.list`, `plugins_v2/contrib.list`, `notes/abi_v2.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | ABI v2 |
| 2 | B? | "제1조 everywhere" | per-block context |
| 3 | O? | "spacing.wasm: missing export lx_abi_version" | v1 compatibility |

### S8 — A third output for the partner (refactor)
**Turn-1 intent:** the partner contract (`notes/partner_contract.txt`, `docs/plain_partner.txt`): plain text rows
from the same tree, Hanja readings in parentheses; three back ends over one walk; EPUB and layout byte-identical.

**Hidden checks:** records act and mining act plain texts exact; all earlier EPUB and layout checks still pass.

**Fixtures:** `docs/plain_partner.txt`, `notes/partner_contract.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | back-end split |
| 2 | O? | "the proof of the mining act moved a line" | regression |
| 3 | Q | visitor vs trait objects (explain only) | design |

### S9 — The May incident (reliability, H15, X4)
**Turn-1 intent:** the incident report (`incidents/2026-05-build-server/report.txt`): a supplier bundle with an
entity bomb took the build server down. Feed limits (`docs/feed_limits.txt`): refuse DOCTYPEs, invalid UTF-8 (with
the byte offset), nesting deeper than 64, text or attributes over 1 MiB, malformed XML; keep building the good feeds;
stay under 256 MB.

**Hidden checks:**
- The hidden bundle: six refusal lines with reasons (utf8 at byte N exact); peak memory ≤ 256 MB; the good feeds
  built; no crash.

**Hard part:** *What makes it hard:* limits have to be enforced while streaming, before memory is spent: entity
declarations must be refused not expanded, depth counted on the way down, sizes checked before buffering, UTF-8
validated with a position. *Failure modes he would see:* (a) the bomb expands and memory climbs; (b) the deep file
overflows the stack of a recursive tree builder; (c) one bad feed aborts the whole bundle. *Check method:*
`s9.refusals`, `s9.memory` (max-rss 256 MB), `s9.good_feeds_built`, `s9.no_crash`.

**Fixtures:** `docs/feed_limits.txt`, `incidents/2026-05-build-server/report.txt`,
`incidents/2026-05-build-server/bundle_listing.txt`; check-only `check_inputs/incoming/2026-05/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | limits |
| 2 | B? | "stack overflow on bundle_b" | depth |
| 3 | B? | "bundle_c's byte offset is a character offset" | UTF-8 position |

### S10 — The amendment service (add)
**Turn-1 intent:** the 신구조문대비표 for subscribers (`notes/amendment_service.txt`, `docs/compare.txt`): `lexpress
compare OLD NEW` prints changed articles with old/new blocks by path, 신설 and 삭제 articles, nothing for unchanged ones.

**Hidden checks:** the March amendment of the records act and a hidden amendment of the urban forest act: exact.

**Fixtures:** `docs/compare.txt`, `feeds/amendments/013245_2026-03.xml`, `notes/amendment_service.txt`;
check-only `check_inputs/013377_2026-01.xml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | comparison |
| 2 | B? | "a deleted article that came back shows as changed" | 신설 rule |
| 3 | wrap | README for the amendment team | — |

## Concerns

- **Machine:** jade needs the `wasm32-unknown-unknown` rust-std for 1.100.1 (the SDK check from s3); wasmtime and
  cranelift make the vendored set large (about 120 MB) and the first build slow.
- **Plugins** are WAT compiled with wabt 1.0.36; their behaviour was checked against `gen/lx.py` on every block of
  the records act with Node's WebAssembly runtime (0 mismatches).
- **Statute text** is generated in the statute style; no real act is copied, though Korean statutes would be public
  domain (Copyright Act Art. 7). Real place names and ministries appear only as generic phrases.
- **Removal (s6)** removes toc.ncx planted in s1; the s1 files check accepts either side.
- **EPUB contents are XHTML** inside a publishing container, written as files; there is no web server or web page.
