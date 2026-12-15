# mboxer — mail archive merge, search and export (Go 1.27, cobra + x/text, SQLite catalogue (mattn/go-sqlite3, cgo) from s2, FTS5 index from s8, terminal person viewer in s10, offline, no web)

**Status:** new · **Domain:** docs / ops (email archives, data protection) · **Depth:** 5/5

**Persona:** Thomas, 52, Unix sysadmin who ran the mail servers at a Dutch university for twenty years and volunteers
as IT person for a refugee-support charity in Utrecht, Netherlands (about 25 staff, volunteers come and go). Over 15
years the charity's mail has scattered: Thunderbird mbox on the old office PC, Outlook `.eml` exports from a previous
volunteer, Maildir from the old hosting server (on a USB stick) and Apple Mail `.mbox` files. The board needs GDPR
subject-access search and a 7-year retention policy for casework mail with legal holds. Expert in mail formats, shell
and Perl; Go is new. Principal-level and unhurried. He wants code a successor volunteer can read and nothing that
deletes without a log.

**Why not an existing tool:** The mail must not leave the building or go into a cloud e-discovery tool. A full mail
server with a search index is far too much for a volunteer to keep running. Thunderbird can't merge or dedupe four
formats into one archive, and it can't produce an export per person. He wants one program on the office Linux laptop,
with code he can read, that a successor can run.

## Stack

**Language / toolchain:** Go 1.27 (go directive ≤ 1.27), modules vendored. Tests with `go test` (the s10 terminal viewer
is driven through an `io.Reader`/`io.Writer` pair in tests, no real terminal).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| spf13/cobra 1.9 | subcommands (`import`, `list`, `search`, `export`, `erase`…) with shared `--archive` persistent flag | `vendor/` | s1 |
| golang.org/x/text | charset decoders (`charmap`, `japanese`, `htmlindex` label lookup) and `unicode/norm` + `cases` for search folding | `vendor/` | s1 |
| mattn/go-sqlite3 1.14 | SQLite for the archive catalogue (messages, provenance, identity decisions); cgo with the bundled SQLite amalgamation (≈ 11 MB vendored); Linux only, which is all the charity runs | `vendor/` | s2 |
| SQLite FTS5 (in the bundled amalgamation, enabled with `-tags sqlite_fts5`) | the s8 on-disk incremental search index (X2); without the tag `CREATE VIRTUAL TABLE … USING fts5` fails with "no such module: fts5" | — | s8 |
| `embed` + `PRAGMA user_version` (std, own code) | ordered schema migrations shipped inside the binary; no migration framework needed for one embedded DB | — | s2 |
| `bufio` + `text/tabwriter` (std) | s10 terminal person viewer for Fleur: type a name, see the summary and the mails, pick one to read the conversation; line-based so it also runs from a script | — | s10 |

**Kept hand-written (the measurable core):** mbox dialect detection and splitting, the MIME tree parser and its
repairs, RFC 2047/2231 decoding, the windows-1252-labelled-as-latin-1 judgement, a UTF-7 decoder (x/text has none),
the identity/dedupe rules, JWZ threading, the query grammar (translated to SQL/FTS5, never passed through raw), the
export packager and the erasure/tombstone logic. No mail-parsing library (enmime, go-message) and no external search
engine (bleve) is used: Thomas wants to read the code that decides what is a duplicate.

**System libraries (pkg-config):** none; cgo needs gcc (present). The bundled amalgamation compiles once per cold
cache (≈ 65–70 s), then sits in `.gocache/`.

**Vendoring:** FRAMEWORKS.md → Go recipe: `go mod tidy && go mod vendor` locally; in the session
`GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local GOCACHE=$PWD/.gocache` (cgo on, the default). `vendor/` and `.gocache/` are gitignored;
`go.mod` and `go.sum` stay tracked. `go mod vendor` only copies packages the code imports, so a later module is added
by the tester (go.mod + re-vendor + go.sum) before the session that needs it.

**Growth set:** s1 vendors cobra + x/text. s2: tester adds mattn/go-sqlite3 (he tells the model it was added,
for the archive catalogue). s8 needs no new module, only the `sqlite_fts5` build tag (the model has
to find that out and put it in the build instructions and tests); s10's terminal viewer is std.

**Size:** `vendor/` ≈ 11 MB in s1, ≈ 22 MB from s2 (x/text ≈ 10 MB, mattn ≈ 11 MB incl. the SQLite amalgamation,
cobra < 1 MB), gitignored; build cache ≈ 150 MB, gitignored. Tracked repo < 10 MB: the persona's `mail_archive/` (≈ 18
MB of synthetic mail) sits next to the project, gitignored; the s8 bulk mailbox set (≈ 241 MB, 75k messages) is made
by the generator outside git. The archive folder the tool writes in tests lives under a gitignored `work/`.

## Feasibility

**Verdict: FIX**, checked 2026-12-07.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cobra + x/text (s1) and mattn/go-sqlite3 (s2) vendored with `go mod vendor`; mattn's bundled build proven offline on the target machine, FTS5 working with `-tags sqlite_fts5`; cold build ≈ 65–70 s (cgo), cached after |
| Run offline | PASS | local files only; no server, no browser: the s10 person view is a terminal viewer |
| Assets obtainable | PASS | all mail generated from one message model (invented staff/clients/partners on example.org/.com/.net, TEST-NET IPs): Thunderbird mboxo/mboxrd/CRLF, Maildir, Apple .mbox packages, a truncated mbox, an Outlook EML export with no-ID mail, a 400-copy newsletter, colliding ids, policy/hold/request letters; no real mail |
| Testable objectively | PASS | truth per canonical message (decoded fields, body sha, every copy), dedupe counts, 15 query hit sets, threads, SAR set incl. Bcc-only, retention and hold sets; a From_ split and a subject decode of the stored files agree with truth |
| Size | FIX | the s8 "10 GB / 1.2M messages" set was not realistic to generate and import in a session; now ≈ 241 MB / 75k messages from the generator (outside git; cut from 400k on 2026-12-11 to fit the 300 MB per-session staging cap), still too big to re-parse per search within 1 s and 300 MB |
| Growth | FIX | s10 dropped the "main.go is a monster, split it" refactor and the Windows `.exe`; now simplify + terminal person viewer + a read-only second-user support turn |
| Vendored weight | FIX | modernc.org/sqlite (≈ 230 MB vendored) replaced by mattn/go-sqlite3 (≈ 11 MB, cgo, bundled amalgamation): SQLite + FTS5 are central here, so a smaller SQLite rather than no SQLite |

**Fixes applied:**
- Stack/Growth/Size: modernc → mattn/go-sqlite3 (bundled). FTS5 needs `-tags sqlite_fts5`; s8 makes that a real
  finding (B? turn "no such module: fts5", hidden check that the build instructions carry the tag). Persona is Linux
  only; the cross-compile check and the `.exe` turn are gone.
- s8 scale: 10 GB / 1.2M → ≈ 1.3 GB / 400k → (2026-12-11 staging cap) ≈ 241 MB / 75k messages; timings adjusted (index build < 5 min, queries < 1 s, RSS < 300 MB).
- s10 reshaped: no `main.go` split; T5 is now a support turn (Fleur's read-only account vs SQLite WAL files).
- 2026-12-11 (green-field fork, enrichment): no web anywhere. The s10 local person page (`mboxer serve`, net/http +
  html/template, httptest checks) became a terminal person viewer (`mboxer view`, line-based on stdin, plus `mboxer
  person NAME [--csv FILE]`); the HTML-escaping turn became control-character escaping with a new fixture
  (`extra/s10/receptie_nieuw.mbox`); the CSV download became "save as CSV". Fixture names are explicit per session;
  the idea's counts follow the data (Inbox has 12 unquoted "From the minutes" lines). Specs live in `checks/mboxer/`.
- All fixture names point at the persona's `mail_archive/` layout; counts (5,074 → 4,358, 337 no-ID EMLs, 1,184 → 616
  attachments, 24-message SAR, 1,702 retention, 3 hold-blocked) match the generated truth; the SAR person is Ayşe
  Yılmaz (dotless ı) as in her request letter; holds are by person, as in the hold list.

## Assets

**Where the persona keeps it:** `mail_archive/` next to the project (gitignored): `thunderbird_oude_pc/`,
`usb_oude_server/Maildir`, `apple_mail_bestuur/`, `losse_bestanden/`, `outlook_export_anneke/` and `beleid/` (retention
policy, legal-hold list, the subject-access letter).
**Local set:** `catalog/accept/inputs/greenfield/assets/mboxer/` (internal only): `samples/mail_archive/` (2,957 files,
≈ 10 MB) and `samples/extra/` (stretch and scratch-archive mbox files), truth ≈ 7.9 MB, all committed; `samples/bulk/`
and `samples/bulk_nieuw/` (s8, ≈ 245 MB) are generated, listed in the manifest with sha256, never committed.
**Placement:** `samples/mail_archive/` → `mail_archive/` next to the project, whole, before s1; `samples/extra/s1_stretch/`
before s1, `samples/extra/receptie_laptop/` before s3, `samples/extra/s10/` before s10 → `extra/…`; `samples/bulk*/` →
`bulk*/` before s8. Earlier folders stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| Thunderbird profile: Inbox mboxo with unquoted "From the minutes" lines, Sent mboxrd with Bcc, Casework CRLF; RFC 2047 traps, obsolete dates | generated (gen/mailgen.py, seed 3502), own work | 4 MB | s1, s2, s5 |
| old server Maildir (cur/new/tmp, flags, subfolders) | generated | 5 MB | s1, s2 |
| Apple Mail .mbox packages + a truncated loose mbox | generated | 0.6 MB | s2 |
| MIME/charset layer across all sources (nested parts, missing boundary, QP, cp1252-as-latin-1, KOI8-R, UTF-7, ISO-2022-JP, html-only, RFC 2231 names, repeated office-form PDFs, self-reference + reference cycle) | generated | — | s3, s6 |
| Outlook EML export (CRLF, ≈ 30 % no Message-ID, `<1@localhost>` collisions, winmail.dat) + 400-copy newsletter | generated | 6 MB | s4 (X1) |
| policy, legal-hold list, subject-access letter | generated | 2 KB | s5, s7, s9 (X3) |

**Generated, not committed:** `--seed 3502 --bulk samples/bulk --messages 75000` writes 3 mbox files of 25k
messages (≈ 241 MB, ≈ 15 s) for s8; `--bulk-tag nieuw --messages 1000` the 1,000 new ones; one of the 3 files also
serves as the "really big mbox" for the s1/s2/s3 L turns. Hashes are in `MANIFEST.json`.
**Truth:** `truth/messages.csv` (one row per canonical message with every copy), `truth.json` (dedupe counts, colliding
ids, attachment counts, reference traps, 15 searches, SAR set, retention set, hold people, hold-blocked erasures),
`mass_mailing.csv`.
**Gaps / synthesised stand-ins:** texts are short template sentences; winmail.dat payloads are random bytes after the
TNEF signature (the product only notes them). Thread truth for replies with lost References is "joins by subject
within 30 days".

## Product thinking

**Vision.** One file-based archive of every message the charity ever had, with each message stored once. Messages
are decoded correctly whatever charset or MIME mess they came in, they are searchable by person, date and content,
they are threaded into conversations, and they can be exported for one data subject or erased under a retention
rule. All of it is provable from a CSV.

**Who uses it and why.**
- Thomas: imports, searches and exports.
- The data-protection contact on the board: receives the subject-access exports and the retention reports.
- Later another volunteer, Fleur, who takes over in month 10.

**Core domain model.**
- `Source`: a mbox file, Maildir, EML folder or Apple .mbox package, with its import provenance.
- `Message`: raw bytes (kept), parsed header map, MIME tree of `Part`s (content-type, charset, transfer encoding,
  filename, body bytes).
- `Identity`: Message-ID + a normalised content hash.
- `Archive`: an append-only store of raw messages (blobs by hash) plus a SQLite catalogue (messages, sources,
  identity decisions, labels, tombstones) with a schema version and ordered migrations from s2.
- `Index`: in-memory per run in s5; an FTS5 table in the catalogue from s8, kept in step with imports and erasures.
- `Thread`: JWZ containers.
- `Query`: a field and boolean grammar.
- `Policy`: retention rules + holds.
- `Report`: CSV.

**What makes it grow over months.**
- Each new source brings its own breakage: Outlook EMLs without IDs, Japanese newsletters, an Apple export.
- The board's needs move from "find" to "export for a person" to "erase".
- Volume grows from one mailbox to well over a gigabyte.
- A handover is coming.

**Hard technical cores.**
- mbox dialect detection: mboxo/mboxrd quoting of `>From `, mboxcl2 `Content-Length`, CRLF vs LF.
- MIME parsing: nested multiparts, broken boundaries, missing final boundary, base64 with garbage, quoted-printable
  soft breaks.
- Charsets: ISO-8859-1/15, windows-1252 mislabelled as ISO-8859-1, ISO-2022-JP, UTF-7, KOI8-R. The tables come
  from x/text; choosing the right decoder for a lying label, and UTF-7 (not in x/text), are own code.
- RFC 2047 encoded words (adjacent words joined, split multibyte characters) and RFC 2231 filename continuations.
- Dedupe without a reliable Message-ID.
- JWZ threading.
- A persistent incremental on-disk index (SQLite FTS5 driven by the own query grammar).
- Schema migrations that re-evaluate identity (s4) and add the index (s8) on archives that already hold real mail.
- Erasure that really removes data from the store, the index and SQLite's own leftovers (free pages, WAL).

**Done at month 10.**
- `mboxer` imports all four source types idempotently into one archive folder and dedupes with explained decisions.
- It decodes every header and body correctly and extracts attachments (stored once).
- It searches with a small query language, shows threads, and produces subject-access export packages.
- It applies retention and erasure with audit CSVs.
- It handles a 75,000-message archive incrementally.
- It has a read-only terminal person viewer (`mboxer view`, with `mboxer person NAME` as its scriptable twin) and a
  README for Fleur.

**Session-killer guards.**
- Turn 1 of every session: "the mail is in mail_archive/ next to the project, I can't copy anything else over" and
  "keep builds in the project folder, /tmp gets cleaned".
- The persona's whole `mail_archive/` folder (see Assets) is in place from s1; each prompt names the part it means.
- No real personal data: synthetic names and addresses on `example.org`/`example.nl`.
- Q turns ask for an explanation only, no changes yet.
- Turn 1 of s1 names the vendored set (cobra and golang.org/x/text in `vendor/`, no internet, nothing else);
  s2 says the sqlite package was added. The environment sets the Go offline variables (FRAMEWORKS.md). No
  prompt ever asks to install or download anything.

**Product over months:** read and list → one archive with dedupe → bodies, charsets, attachments → Outlook EML
exports (clash) → search → threads → subject-access export → 75k-message incremental FTS5 index (clash) → retention and
erasure (clash) → simpler queries + terminal person viewer, handover.

**Planted clashes (X):**
- **X1 (s2 → s4): Message-ID as identity.** In s2 every source is a well-behaved mailbox, so "same Message-ID = same
  message" is the natural dedupe key. In s4 the Outlook EML export brings:
  - 30 % of messages with no Message-ID;
  - a mass mailing where the server gave 400 different recipients' copies the same ID;
  - copies of the same sent mail in Sent (with Bcc and no Received headers) and in a colleague's Inbox (with Received
    headers and a footer added by the list server).

  A Message-ID key glues different messages together and misses real duplicates; the s2 catalogue naturally has
  `UNIQUE(message_id)`. Identity has to become a decision with stated rules, and earlier dedupe results must be
  re-evaluated by a schema migration (drop the unique key, add identity groups) without losing any raw copy.
- **X2 (s5 → s8): an in-memory index per run.** s5 search is naturally "load the archive, build an index, answer the
  query". At 75,000 messages (≈ 240 MB of mail) in s8 that takes seconds and far more RAM than the 300 MB budget per search. An on-disk incremental index needs segment files, a
  doc-id mapping and deletes; in practice an FTS5 table that must be backfilled by a migration on a 75k-message
  archive and kept in step with every import. That changes how s6 threads and s7 exports find messages.
- **X3 (s2 → s9): an append-only archive vs erasure.** The s2 store is append-only, with provenance logs that quote
  subjects and addresses. GDPR erasure in s9 must really remove a person's messages from the store, the index, the
  thread cache, the attachment store (only when no other message uses that attachment) and the logs. A plain SQL
  `DELETE` is not enough: the text survives in SQLite free pages, the FTS5 shadow tables and the `-wal` file until
  `secure_delete`, an FTS rebuild/optimize, `VACUUM` and a WAL checkpoint. Re-importing the original source must not
  bring them back, which needs a tombstone that stores no personal data.

**Fixtures:**
- One generator script (see Assets) builds synthetic mailboxes from a message model: people, threads, attachments and charsets.
  It uses its own MIME writer, which can be told to emit specific malformations, plus writers for mbox (o/rd/cl2),
  Maildir (cur/new, flags `:2,FRS`), EML folders and Apple .mbox packages.
- truth.json holds per-message canonical fields (decoded subject, from, date in UTC, body text sha, attachment names
  and shas), duplicate groups, thread trees, query results and export sets.
- The s8 bulk set (≈ 241 MB, 75k messages) is generated by the same script outside git.

**Test surface:**
- `mboxer import SRC... --archive DIR` prints a CSV summary.
- `mboxer list --archive DIR [--query Q]` prints CSV: id, date_utc, from, to, subject, attachments, source.
- `mboxer show ID`, `mboxer dupes`, `mboxer thread ID`.
- `mboxer search Q`, `mboxer export --person ADDR -o DIR`, `mboxer retention --policy FILE --dry-run`,
  `mboxer erase --person ADDR`.
- All of these print CSV. QA compares by decoded fields, never by internal ids.
- s10: `mboxer person NAME [--csv FILE]` prints the person summary and rows; `mboxer view` is the same view as a
  line-based terminal viewer (prompts on stdin, so QA feeds it scripted input). QA compares its rows with the CLI CSV.
  `go test ./...` must pass offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the old mail** (add) | Go tool; read the Thunderbird mbox files and the old server Maildir; list every message as CSV (date, from, to, subject); later turns add a per-source summary (count, date range), a Maildir flags column and `--since`/`--until` | mboxo vs mboxrd `>From` unquoting; a body line starting "From " not a separator (mboxo ambiguity: blank line + "From addr date"); CRLF mbox; RFC 2047 subjects (Q and B, adjacent words joined without space, UTF-8 split across two encoded words, `=?iso-8859-1?q?Caf=E9?=`); dates with obsolete zones (EST, "GMT+0100", missing seconds, 2-digit year) → UTC; Maildir flags; folded headers | mail_archive/thunderbird_oude_pc (Inbox mboxo with "From the minutes" lines, Sent mboxrd, Casework CRLF) + usb_oude_server/Maildir | start, B?, Q, add, support, L, M, add, B?, Q, wrap | cobra, golang.org/x/text in `vendor/` |
| 2 | **One archive** (add, SQLite catalogue) | import everything into one archive folder, each mail stored once; re-running the import must be safe; later turns add an import-run history, a read-only `verify` and a doubles listing with all sources | dedupe by Message-ID (case of `<…>` normalised); same mail in 3 sources → 1; re-import idempotent (counts 0 new); provenance list keeps all 3 sources; Apple .mbox package; truncated last message of a mbox reported, not dropped silently; archive survives kill mid-import; catalogue = SQLite v1, transactional imports, concurrent `list` during import (busy timeout) | + apple_mail_bestuur/*.mbox, losse_bestanden/kopie_inbox_2018.mbox (truncated); 5,074 copies → 4,358 | start, B?, add, Q, reliability, add, L, M, T, B?, wrap | tester adds mattn/go-sqlite3 (go.mod + re-vendor); the prompt says it was added |
| 3 | **Bodies + attachments** (add) | message text and attachments out; many mails show garbled characters; later turns add a charset report (claimed vs used), an attachment listing and a MIME outline in `show` | nested multipart/mixed > alternative > related; missing final boundary; boundary appearing inside base64; QP soft breaks + `=` at end; charsets: cp1252 labelled iso-8859-1 (€ 0x80, curly quotes), ISO-2022-JP newsletter, KOI8-R, UTF-7; RFC 2231 `filename*0*=UTF-8''Aanvraag%20…` continuations; winmail.dat noted not decoded; attachments stored once by sha; text/html-only → text by stripping tags (stated) | the same older sources (≈ 360 messages with planted MIME/charset breakage; 1,184 attachment parts → 616 files) | start, B?, add, B?, Q, add, M, T, L, wrap | none new |
| 4 | **The Outlook exports** (support, **X1**) | old Outlook .eml folders from Anneke's time found; import them too, no doubles, no copy lost; later turns add a list of skipped non-mail files with reasons, Dutch Outlook folder names mapped to existing labels, and the rule named per doubles group | 30 % no Message-ID → content-identity rule (from+date+subject+body hash, stated); 400 mass-mail copies sharing one ID are NOT one message (different To, different body footer) — judgement; Sent copy (Bcc, no Received) == colleague Inbox copy (Received + list footer) → same message, with rule explained; earlier s2 groups re-evaluated without losing messages; EML with CRLF + Outlook date format; schema v1→v2 migration on the s3 archive (no raw copy lost, idempotent) | outlook_export_anneke/ (1,563 .eml incl. the 400 newsletter copies), overlaps the older sources | start, X, add, B?, add, Q, M, T, C?, B?, wrap | none new |
| 5 | **Search** (add) | a former client asked what the charity holds about her; find every mail mentioning her by name or address; count-only mode; later turns add a matched-in column with a snippet and `subject:`/`label:` fields | query `from:` `to:` `cc:` `after:` `before:` `has:attachment` + words + "phrases" + AND/OR/NOT; diacritic-insensitive (Ayşe = Ayse), case-insensitive; address matching both `a.b@x` and display name; words inside attachment names; quoted-reply text counted (stated); results order (date) stable; 2,000-hit listing without N+1 (< 2 s) | whole archive (4,772 msgs); 15 queries with truth sets | start, B?, add, Q, M, T, L, B?, L, wrap | none new |
| 6 | **Conversations** (add) | `thread` for one mail: the tree of replies; later turns: overview of all conversations with a person filter, waiting-for-answer list, threaded search results | JWZ: References + In-Reply-To; missing parents (dummy containers); reply with broken References but same subject "Re: AW: Fwd:" — subject fallback only within 30 days (stated); Dutch "Antw:" and German "AW:" prefixes; same-subject "Vraag over huurtoeslag" threads from different years not merged; self-reference + reference cycle; thread order | whole archive (2,159 threads incl. traps) | start, B?, add, add+Q, add, B?, T, wrap | none new |
| 7 | **Subject-access export** (add) | a folder with all mails of one person, attachments and a list of contents; later turns: checksum file and dry run, per-year/role table, summary page | export package: eml copies + attachments + index.csv; other people's attachments in the same mail are kept (stated); messages where she is only in Bcc found via Sent copy; date filter; export is reproducible (same bytes twice, sorted); filenames safe on Windows (`:` `?`, 255 limit) | whole archive + beleid/verzoek_inzage_2026-11.txt (24 messages, 5 Bcc-only, two addresses) | start, B?, add, add+Q, M, T, C?, wrap | none new |
| 8 | **The whole lot** (optimise, **X2**, FTS5 migration) | the rest imported, 75,000 mails; every search takes ages and the old laptop runs low on memory; later turns add an index status with an index-vs-catalogue check and result paging | persistent on-disk index; search < 1 s on the 75k set; build with `-tags sqlite_fts5` recorded (B? trap: "no such module: fts5"); new import updates index incrementally (< 1 min for 1k new msgs); RSS < 300 MB; results identical to s5 truth on the s5 subset; index corruption → rebuild with message; threads/export use the index; v2→v3 FTS5 backfill (resumable), user query text never raw in MATCH, s5 folding preserved | generator `--bulk --messages 75000` (≈ 241 MB, outside git) | start(L), W?, add, C?, Q, reliability, O?, M, B?, wrap | none new (FTS5 needs only the `sqlite_fts5` build tag) |
| 9 | **Retention + erasure** (reliability, **X3**, remove) | retention dry run under the policy and the hold list; later turns: the real run with a log, erasure of a person with a preview, hold report, labels dropped | retention policy file (folder/label + age + hold list); dry-run CSV == truth; erase removes from store, index, thread cache, attachment store only if unreferenced, logs (no subject/address left: grep the archive dir for her address = 0 hits); re-import of original source does not resurrect (tombstone by hash, no personal data); legal hold beats erasure (refuse + say why); remove: the unused "tags" feature from s6 follow-ups; SQLite free pages/WAL/FTS shadow tables hold no trace (grep raw DB files) | beleid/bewaarbeleid_2027.txt, juridische_bewaarplicht.txt; erasure target spread across all sources | start, add, add, add, X, B?, add+Q, M/remove, reliability, wrap | none new |
| 10 | **Simpler for Fleur** (simplify/outside/support, terminal person viewer) | Fleur takes over next month; the query syntax confuses her; she wants to type a person and see everything, summary at the top; later turns add the small terminal viewer, save as CSV and a README she can follow | golden battery (all earlier list/search/export outputs) unchanged; `person:` = from/to/cc/bcc/body with old syntax still accepted; `go vet` clean; viewer reads a catalogue another user owns read-only; viewer rows == CLI CSV; control characters in subjects never reach her terminal; unknown pick → message, not a crash | `extra/s10/receptie_nieuw.mbox` (3 mails with control characters / markup in subjects) | start(simplify), O?, outside, W?, support, Q, add(outside), Q, wrap | none new (bufio + text/tabwriter are std) |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend as in tapedeck.md (B L Q M O T C W X + product moves; `?` = must really happen, fallback in brackets).

### S1 — Read the old mail (add)
**Turn-1 intent:** the charity's old mail sits on two dead machines and he has to answer for what is in it, so he is
building a Go tool, `mboxer`, to sort it out. First scope: read the Thunderbird mbox files and the old server's
Maildir folders in `mail_archive/` and list every message as CSV (date, from, to, subject, source file), subjects and
names readable (much Dutch with accents). Only cobra and golang.org/x/text, in `vendor/`; no internet.

**Deps before this session:** cobra, golang.org/x/text in `vendor/`.

**Hidden checks:**
- 4,587 messages total (Inbox 1,703, Sent 1,023, Casework 484, Maildir 1,377 = INBOX 620 + .Sent 322 + .Casework
  283 + .Archief.2012 152). Counting the 12 unquoted "From the minutes" body lines as separators gives 1,715 for the
  Inbox (a fail).
- mboxrd (`extra/s1_stretch/rd_quoting.mbox`): `>>From` becomes `>From` on read, and the body sha is checked.
- RFC 2047:
  - adjacent encoded words are joined without the space between them;
  - a UTF-8 "é" split across two B-words decodes correctly;
  - `=?iso-8859-1?q?Caf=E9_Noord?=` decodes ("_" → space);
  - lower-case `=?utf-8?b?` works;
  - an encoded word inside a quoted display name ("=?UTF-8?Q?M=C3=BCller?=" <a@b>) is decoded and shown.
- Dates: EST, "GMT+0100", minute-only and 2-digit-year headers → UTC as in truth (e.g. the old server's "Vraag over
  taalcafé" reply `<0d8caefeff3a.1295052821@mx.example.com>` with an EST date → 2011-01-15T00:53:41Z).
- Folded To with 40 recipients.
- CRLF mbox.
- (rule R_summary, turn 4) (new) Per-source summary: message counts 1,703 / 1,023 / 484 / 620 / 322 / 283 / 152 (Maildir split per subfolder), and oldest and
  newest UTC date per source equal the truth min/max for that source.
- (rule R_flags, turn 8) (new) Maildir flags column: counts of S, R, F and T per subfolder equal truth; `tmp/` files are not listed (stated);
  `new/` mails show as unread.
- (rule R_since_until, turn 10) (new) `list --since 2015-01-01 --until 2015-12-31` returns exactly the truth messages whose UTC date falls in 2015,
  both ends inclusive (stated zone).

**Stretch (driver pulls if the model finishes early):** a mboxcl2 reader that trusts `Content-Length` when it is
right and falls back to From_ lines when it is wrong [sent_cl2.mbox gives 1,023 messages, same body shas as Sent];
a `detect FILE` command naming the dialect (mboxo / mboxrd / mboxcl2, LF / CRLF) [matches truth per file];
a Message-ID column in `list` [equals truth ids; blank where the header is missing].

**Fixtures:** `mail_archive/thunderbird_oude_pc/Mail/Local Folders/Inbox` (mboxo, 12 unquoted "From the minutes …"
body lines), `…/Local Folders/Sent` (mboxrd), `…/Local Folders/Casework` (mboxo, CRLF) with their `.msf` stubs, and
`mail_archive/usb_oude_server/Maildir/` (`cur/new/tmp`, flags, subfolders `.Sent`, `.Casework`, `.Archief.2012`; 3
half-delivered files in `tmp/` that must not be listed). Stretch: `extra/s1_stretch/sent_cl2.mbox` (the Sent mail as
mboxcl2, 2 `Content-Length` headers off by a few bytes) and `extra/s1_stretch/rd_quoting.mbox` (mboxrd `>From`
quoting). Truth gets per-source counts, min/max dates and flag counts.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | mbox split, header decoding |
| 2 | B? (fallback Q) | Inbox yields "mails" that are half a sentence starting with "From the minutes of…" / Q: how the tool finds where one mail ends in an mbox (explanation only) | mboxo ambiguity |
| 3 | Q | why dates differ from what Thunderbird shows (an hour off) | UTC vs local display, stated |
| 4 | add | a short summary per source file or folder: how many mails, oldest and newest date | per-source counts, Maildir split per subfolder |
| 5 | support | the Casework file from the old PC gives stray `\r` in subjects | CRLF handling |
| 6 | L | how a really big mbox fares (an 80 MB one exists, maybe worse) (a generated 25k-message file) | streaming read, not ReadFile |
| 7 | M | dates in Amsterdam time with offset in the CSV | timezone option |
| 8 | add | the old server's read/replied/flagged marks as a column in the list, so he can see what it had marked | Maildir flag suffixes, `new/` = unread |
| 9 | B? (fallback T: only the flagged Maildir mails from 2009) | some subjects still show raw `=?utf-8?…` (the split multibyte one) | encoded-word joining |
| 10 | add+Q | list only one year's mail (`--since`/`--until`); and whether `--archive` can be set once instead of on every command (explanation only) | inclusive date filter in the stated zone; cobra persistent flags vs env/config precedence |
| 11 | wrap | clean build and a short README | `go vet`, `go test` offline from vendor/ |

### S2 — One archive (add)
**Turn-1 intent:** one archive folder with every mail stored once across all sources, so there is a single place to
look; the import must be re-runnable when more files turn up, without doubles. Also the board laptop's Apple Mail
export in `apple_mail_bestuur/` and a loose copy in `losse_bestanden/`. The sqlite package has been added to the
project for tracking what is in the archive.

**Deps before this session:** tester adds mattn/go-sqlite3 (go.mod + re-vendor); the turn-1 prompt says so.

**Hidden checks:**
- The older sources overlap: 5,074 raw copies → 4,358 unique messages by truth.
- Message-ID normalisation: angle brackets, surrounding whitespace, case of the domain part only.
- Re-import gives "0 new".
- Provenance: each message lists all its sources.
- Apple .mbox package (`mbox` file + `table_of_contents`) read.
- kopie_inbox_2018.mbox: the last message is cut off halfway, imported and marked, and named in the summary.
- An archive killed at 50 % of an import leaves no half-written message; the next run completes.
- The archive format holds the raw bytes unchanged (sha of the stored raw == source raw after un-quoting).
- The catalogue is a SQLite file with `PRAGMA user_version` = 1 and migrations embedded in the binary; a fresh archive
  and a re-opened one give identical `list` output. Each import runs in transactions (kill test above passes).
- (rule R_history, turn 3) (new) Import history: after importing the s1 sources, then apple_mail_bestuur, then losse_bestanden twice, the
  history has 4 runs in order; their "new" counts sum to 4,358, the last run shows 0 new, and the truncated message is
  counted as broken in the run that met it.
- (rule R_doubles, turn 6) (new) Doubles listing: the groups with 2 or more copies equal the truth duplicate groups of the older sources; the
  sum over groups of (copies − 1) is 716 (5,074 − 4,358); each group lists every source path and folder.
- (rule R_verify, turn 4) (new) `verify`: re-hashes every stored raw message against the catalogue and reports 0 problems on a clean archive;
  after QA flips one byte in one stored message it reports exactly that message, and it never changes anything.

**Stretch (driver pulls if the model finishes early):** `import --dry-run` [reports the same new/known/broken counts
as the real run; the archive folder is byte-identical before and after]; a per-source count table [messages and date
range per source equal truth]; `show --raw ID` writing the stored bytes back out [sha equals the truth raw sha].

**Fixtures:** the s1 sources + `mail_archive/apple_mail_bestuur/Bestuur.mbox/` and `Fondsen 2019.mbox/` (Apple
packages: `mbox` + binary `table_of_contents`) + `mail_archive/losse_bestanden/kopie_inbox_2018.mbox` (last message
cut off).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | archive layout, dedupe v1 |
| 2 | B? (fallback L) | import summary says 5,074 imported but list shows fewer; which were skipped | explained dedupe report |
| 3 | add | a history of the import runs: when, which source, how many new, how many already there, how many broken | run records, truncated mail counted as broken |
| 4 | add+Q | a `verify` command that re-checks every stored mail against its record without changing anything; and which copy is kept when the same mail is in 3 places (explanation only) | hash re-check, read-only; provenance design |
| 5 | reliability | USB stick pulled during an import; list now shows one mail with no subject | atomic writes |
| 6 | add | a way to see the doubles: each mail that was found more than once, with all the places it came from | duplicate groups, provenance |
| 7 | L | the big test mbox import took X min; is that acceptable | write throughput, fsync strategy |
| 8 | M | keep the folder name too (Casework vs Inbox matters) | folder labels per provenance |
| 9 | T | list only what came from the old server's Casework folder | provenance + list filter |
| 10 | B? (fallback Q: whether two imports can run at once, his and the director's, explanation only) | ran list during an import and got "database is locked" | busy_timeout / WAL, one writer |
| 11 | wrap | README on importing | — |

### S3 — Bodies and attachments (add)
**Turn-1 intent:** the contents, now that the mails are in one place: `show` a mail with readable text, and extract
the attachments into a folder, each file once even if it was sent 20 times. Many mails show garbled characters in the
text, especially those from the old office PC; those have to come out right.

**Deps before this session:** none new.

**Hidden checks:**
- MIME tree: mixed > alternative (text + html) > related (html + inline image); text preferred.
- Missing final boundary: the body is kept.
- A boundary string inside base64 data (no CRLF before `--`) is not a boundary.
- QP: a `=` at the end of the last line, and `=3D`.
- Charsets:
  - cp1252 labelled iso-8859-1 (98 messages): 0x80 → €, 0x93/0x94 curly quotes. Must be windows-1252 in practice
    (judgement, stated).
  - ISO-2022-JP partner newsletter with escape sequences.
  - KOI8-R client mail.
  - UTF-7 (47 messages from an old client).
- RFC 2231 filename continuations with percent-encoding; `/` and `:` in a filename made safe.
- An inline image with Content-ID is not an "attachment" in the listing (stated rule).
- Attachment store by sha256: 1,184 parts → 616 unique files (the office forms are sent again and again; replies keep
  the attachment).
- winmail.dat is listed and noted "Outlook-only format, not unpacked" (s4 sources).
- (rule R_charset_report, turn 3) (new) Charset report: per declared charset, the message count equals truth; the "iso-8859-1 → decoded as
  windows-1252" row is 98 and the UTF-7 row is 47; messages with no charset label are counted under a stated default.
- (rule R_outline, turn 6) (new) MIME outline: for the planted trap messages, the printed tree (content-type, charset, transfer encoding,
  filename, decoded size per part) equals the truth part list in order; a missing final boundary is flagged on the part.
- (rule R_attachments, turn 5) (new) Attachment listing CSV (message, decoded filename, size, sha256, content type): 1,184 rows, 616 distinct
  sha256, filenames equal the truth decoded names, sizes equal the decoded byte length.

**Stretch (driver pulls if the model finishes early):** `show --part N` writing one decoded part to a file [sha equals
the truth part sha]; forwarded mails (`message/rfc822` parts) shown as nested messages with decoded subject and
sender [equal truth for the 20 planted forwards]; a "most-sent files" listing [top 5 files and their send counts
equal truth].

**Fixtures:** the older sources (s1 + s2 folders; ≈ 360 messages with MIME/charset breakage) and
`extra/receptie_laptop/Doorgestuurd.mbox` (30 mails: boundary/QP/RFC 2231 traps, 3 without a charset label, 20
`message/rfc822` forwards; import it into a scratch archive only, so the whole-archive counts stay). Truth has body
text shas, per-message part lists and the declared-vs-used charset counts.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | MIME parser, charset tables |
| 2 | B? | the euro sign shows as a box in many old mails | cp1252 vs latin-1 |
| 3 | add | how bad the garbling is: a charset report saying, per charset a mail claimed, how many mails and which decoder was really used | declared vs used charset counts |
| 4 | B? (fallback Q) | the Japanese newsletter is all question marks | ISO-2022-JP |
| 5 | add+Q | a list of all attachments (mail, file name, size, type) to see what the forms are; and why 616 files when it reports 1,184 attachments (explanation only) | attachment listing; dedupe by hash |
| 6 | add | `show` should also print the MIME structure of a mail as an outline; that is how he used to debug mail on the university servers | MIME tree, missing boundary flagged |
| 7 | M | for html-only mails, keep the html file next to the text, not only stripped text | output design change |
| 8 | T | attachments from the Casework folder only, 2014 | provenance + attachments |
| 9 | L | does extracting from the big test mbox run out of memory | streaming MIME decode |
| 10 | wrap | README part on show and attachments | — |

### S4 — The Outlook exports (support, X1)
**Turn-1 intent:** the old Outlook export from Anneke's time turned up: folders of about 1,500 .eml files in
`outlook_export_anneke/`; import them too. Concerned about doubles, since she had copies of much that is already in
the archive, and about the opposite: no raw copy may get lost, so he wants to see how many copies are stored in all,
doubles included.

**Deps before this session:** none new.

**Hidden checks:**
- 337 EMLs have no Message-ID. The identity rule must be stated (normalised from + date ±2 s + subject + body-text
  hash). They dedupe against the older sources: 218 match.
- **X1:**
  - The 400 copies of the December 2023 newsletter share one Message-ID but have different To and a per-recipient
    unsubscribe link. They are 400 messages, or one message with 400 recipients; either is fine if stated, but not
    "1 message, the others dropped as duplicates".
  - Sent copies (Bcc header, no Received) and the inbox copies of the same mail elsewhere (Received headers, list
    footer "Info mailing list") are the same message by rule, and the merged record keeps both raw copies.
  - 6 different copier scan mails that a broken client gave the same Message-ID (`<1@localhost>`) are not merged.
- **Migration:** an archive written by the s3 build (QA keeps it from the session, schema v1 with `UNIQUE(message_id)`) opens and is upgraded to
  v2 in one transaction; raw copy count before == after; a second open is a no-op; the identity-decision CSV for old
  groups is produced by the same rules as for new ones.
- Re-evaluating s2 groups loses nothing: the total of raw copies stays the same.
- EMLs with CRLF and Outlook-style headers (Thread-Index, X-MS-Has-Attach), file names with `_` for `:?`, parsed.
- (rule R_labels, turn 5) (new) Folder labels: "Postvak IN" maps to the same Inbox label and "Verzonden items" to the same Sent label as the
  older sources (mapping stated); per-label message counts after import equal truth; project sub-folders keep their
  own label.
- (rule R_skipped, turn 3) (new) Skipped-files report: exactly the 6 planted non-mail files (3 zero-byte .eml, Thumbs.db, 2 Outlook .msg files)
  are listed with a reason each; none is in the archive; the raw copy count rises by exactly 1,563.
- (rule R_identity_explained, turn 6) (new) Identity explanation per group: every merged group names the rule that joined it (same Message-ID, or the
  content rule); the 218 no-ID matches name the content rule; the 6 `<1@localhost>` mails show as 6 groups with the
  reason they were kept apart.

**Stretch (driver pulls if the model finishes early):** `recipients ID` listing every To/Cc/Bcc address over all
copies of a message [for the December 2023 newsletter: the 400 addresses in truth/mass_mailing.csv]; an identity
summary CSV with counts per rule [counts add up to the raw copy total]; a `--folder` filter on `import` to bring in one
Outlook sub-folder at a time [a second full import then adds only the rest; totals equal truth].

**Fixtures:** `mail_archive/outlook_export_anneke/` (`Postvak IN/`, `Verzonden items/`, `Verzonden items/Nieuwsbrief
december 2023/` with the 400 newsletter copies, `Casework/Huisvesting/`, `Casework/Inburgering/`; 1,563 .eml), plus 6
non-mail files among them (3 zero-byte `.eml`, `Postvak IN/Thumbs.db`, 2 `.msg` that are only an OLE header and
random bytes); overlaps the older sources. Truth: mass_mailing.csv, per-label counts, identity rule counts.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | EML import, no-ID identity |
| 2 | X | the December 2023 newsletter shows once with one recipient; it went to 400 people and he needs to know who got it | Message-ID identity breaks |
| 3 | add | the export folder also holds junk that is not mail: a list of every file that was skipped and why, not a silent skip | skip report with reasons |
| 4 | B? (fallback Q) | several different mails merged into one, all with id `1@localhost` | ID collision |
| 5 | add | her Dutch Outlook folder names (Postvak IN, Verzonden items, sub-folders per project) should line up with the folder labels the archive already has | label mapping, project folders kept |
| 6 | add+Q | the doubles list should say for each group which rule joined it; and how two mails without an id are judged the same (explanation only) | per-group rule in the output; stated rule |
| 7 | M | for sent mails keep both copies visible (the charity's and the colleague's) | merged record design |
| 8 | T | everything Anneke sent in 2022 from both the office PC and her Outlook export, once each | identity + list |
| 9 | C? (fallback L: import all 1,563 twice, time it) | it claims "no mail lost" → compare raw copy counts | claim check |
| 10 | B? (fallback Q: what happens to last month's archive folder when the new version opens it, explanation only) | last month's archive opened with the new version gives `no such column identity_group` / it upgrades twice | migration not run / not idempotent |
| 11 | wrap | README note on how doubles are decided | — |

### S5 — Search (add)
**Turn-1 intent:** first subject-access request: former client Ayşe Yılmaz asked what the charity holds about her
(letter in `beleid/verzoek_inzage_2026-11.txt`). Needs every mail mentioning her by name or address, in a date range,
with which have attachments. Has in mind a `search` with words and `from:` `to:` `after:`, and a count-only mode to
size a request before listing it.

**Deps before this session:** none new.

**Hidden checks:**
- 15 queries with exact truth sets.
- "Ayse Yilmaz" matches "Ayşe Yılmaz" (dotless ı), "AYŞE YILMAZ", and her two addresses
  (ayse.yilmaz@mail.example.com, a.yilmaz@example.net).
- A phrase vs separate words.
- `NOT`, and OR precedence (AND binds tighter, stated).
- `to:` matches To, Cc, and Bcc on Sent copies.
- `has:attachment` excludes inline-only images (s3 rule).
- Words in attachment file names are found; words in base64 bodies are found only after decoding.
- A date range is inclusive per the stated zone.
- Quoted replies ("> Ayşe wrote") count as a mention (stated).
- Printing a 2,000-hit result list with sources and attachment counts uses a constant number of catalogue queries
  (joined/batched): < 2 s. One query per hit (N+1) takes ≫ 10 s on the bulk subset and fails.
- (turn 3) (new) Matched-in column: for every hit of the Ayşe queries, the set of places named (from, to/cc/bcc, subject, body,
  quoted reply, attachment name) equals the generator's record of where her name or address was planted.
- (turn 3) (new) Snippet: at most 160 characters, taken from the decoded text, and contains the matched term (folded compare);
  no raw QP or base64 in it.
- (new) Count mode: for all 15 truth queries the count equals the truth set size and matches the number of listed rows.
- (turn 4) (new) `subject:` and `label:` fields: 3 queries each (written into truth) give the exact truth sets; `label:` uses
  the folder labels from s2/s4.

**Stretch (driver pulls if the model finishes early):** saved searches by name kept in the catalogue [running a saved
search gives the same rows as the typed query; list of saved names correct]; `larger:SIZE` [hits equal the truth
messages whose raw size exceeds the bound]; JSON-lines output [one valid object per line, same rows and order as the
CSV].

**Fixtures:** the whole `mail_archive/` (4,772 messages) plus the query list in the prompt; truth: 15 queries, per
message mentioning Ayşe where her name or address was planted, and 6 extra queries (3 `subject:`, 3 `label:`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | index + query grammar |
| 2 | B? (fallback T) | searching `Ayse` finds 12; she wrote more, her name has the ş | folding |
| 3 | add | for the reply to her he must say where she appears in each mail: each hit shows where it matched (sender, recipient, body, quoted reply, attachment name) with a short snippet | matched-in set, decoded snippet |
| 4 | add+Q | search by subject and by folder label too; and how `yilmaz OR tesfay huurtoeslag` is evaluated, which binds first (explanation only) | `subject:` / `label:` fields; precedence |
| 5 | M | `to:` should also find her when she was in Cc | semantics change |
| 6 | T | search limited to the Casework folder and mails with attachments | query + provenance |
| 7 | L | each search now takes about X seconds, with more mail coming (sets up X2) | per-run index cost |
| 8 | B? (fallback Q on quoted replies) | attachment `Aanvraag huurtoeslag Ayşe.pdf` not found by searching `Aanvraag` | filename tokens |
| 9 | L | searching `stichting` gives 2,000 mails and printing takes 20 s though the search seemed quick | per-hit catalogue lookups (N+1) → one joined query |
| 10 | wrap | README on search syntax | — |

### S6 — Conversations (add)
**Turn-1 intent:** search results are a long flat list, and he cannot see who answered whom. `thread` takes one mail
and shows the whole conversation it belongs to, as a tree of replies, also when a mail in the middle is missing from
the archive or a client cut the references. Old clients wrote strange references, so it must always come to an end.

**Deps before this session:** none new.

**Hidden checks:**
- JWZ over References and In-Reply-To, with a dummy container for a missing parent.
- A reply whose References were cut by a client, but same subject "Re: AW: Antw: Fwd: huur" → subject fallback only
  within 30 days and between the same people (stated). "Vraag over huurtoeslag" threads from different years stay
  separate.
- A message that references itself does not loop.
- A cycle across References (A→B→A) does not hang.
- 2,159 threads; tree shapes exact vs truth (≈ 10 % of replies lost References, half of those In-Reply-To too).
- (rule R_overview, turn 3) Conversation overview: 2,159 rows; per conversation the message count, first and last UTC date and the set of
  sender addresses equal the truth tree; dummy containers are not counted as mails.
- (rule R_person_filter, turn 3) Person filter on the overview: for Ayşe's two addresses and for 3 staff addresses the conversations listed
  equal the truth threads containing a message from or to that address.
- (rule R_waiting, turn 4) Waiting-for-reply list: conversations whose last mail came from outside the charity's own domain and is older
  than 14 days before a stated reference date equal the set computed from the truth trees.

**Stretch (driver pulls if the model finishes early):** export one conversation as a single mbox [splitting it back
gives the truth thread's messages in order]; `thread --flat` in date order with indent depth as a column [depths equal
truth tree depths]; a per-conversation "Re:/AW:/Antw:"-free display subject [equals the truth base subject].

**Fixtures:** the whole `mail_archive/` (self-reference and cycle message ids in truth).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | JWZ |
| 2 | B? (fallback Q) | all "Vraag over huurtoeslag" mails form one giant conversation spanning years | subject fallback limits |
| 3 | add | an overview of all conversations, one line each: subject, number of mails, who took part, first and last date; with a filter for the conversations a given person took part in (R_overview, R_person_filter) | threads over the whole archive |
| 4 | add+Q | a list of conversations still waiting for an answer from the charity; and why a thread starts with an empty `(missing)` line (explanation only) (R_waiting) | last-message rule over trees; dummy containers |
| 5 | add | a threaded view of search results: the hits grouped by conversation, newest conversation first, oldest first within a conversation | search + thread, ordering |
| 6 | B? (fallback L: thread view on all 4,772) | `thread` on one old mail never finishes | reference cycle |
| 7 | T | threads for the Ayşe search, only conversations where she wrote at least once | search + thread |
| 8 | wrap | README | — |

### S7 — Subject-access export (add)
**Turn-1 intent:** something to hand over for Ayşe's request (`beleid/verzoek_inzage_2026-11.txt`): `export --person`
or similar makes a folder with all her mails as files, the attachments, and a list of contents with dates and
subjects. The board opens it on a Windows PC, and making it twice gives the same files.

**Deps before this session:** none new.

**Hidden checks:**
- The export set == truth: 24 messages (the request letter gives two addresses and an unaccented spelling).
- Mails where she is only in Bcc are found via the Sent copy.
- Attachments of the included mails are included.
- index.csv sorted by date; filenames safe for Windows (no `:?*"<>|`, < 200 chars, collisions suffixed).
- Exporting twice gives byte-identical files (no export timestamp inside files, or a stated fixed one).
- A message mentioning her only in a forwarded attachment's file name is included with a "found in attachment name"
  reason column.
- (rule R_checksums, turn 3) Checksum file: one sha256 line per file in the package (all files, sorted paths, `sha256sum -c` format or a
  stated equivalent); `sha256sum -c` passes; editing one exported file makes exactly that line fail.
- (rule R_checksums, turn 3) Dry run: reports 24 messages and the truth attachment count, and writes nothing (target folder absent or
  unchanged).
- (rule R_roles, turn 4) Year/role table: messages per year and per role she has in them (sender, to, cc, bcc-only) equal the counts
  from truth; the bcc-only total is 5; the table sums to 24 (role precedence stated when she has two roles).

**Stretch (driver pulls if the model finishes early):** the package also as one zip file [lists the same files;
two runs give byte-identical zips]; an mbox version of her mails [splitting it gives the 24 truth messages]; a
command that re-checks an existing package against its checksum file [passes on a clean package; names exactly the
edited or missing file].

**Fixtures:** the whole `mail_archive/` + `mail_archive/beleid/verzoek_inzage_2026-11.txt` (her request: two addresses,
the "Ayse Yilmaz" spelling). Truth also has her role per message and the attachment count of the 24-message set.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | export packaging |
| 2 | B? (fallback Q) | on the board's Windows PC half the exported files won't open (names with `:`) | Windows-safe names |
| 3 | add | the board's data-protection contact wants to prove later that nothing in the folder was changed: a checksum file for every file in it; and a dry run first that only says how many mails and files would go in (R_checksums) | checksums, dry run |
| 4 | add+Q | a small table for the reply letter: how many mails per year and in what role she appears (sender, to, cc, bcc); and whether other people's attachments in her mails belong in the export, and what was done (explanation only) (R_roles) | counts by year/role; judgement explained |
| 5 | M | also a plain-text summary page (no PDF) for the reply letter | extra output |
| 6 | T | export for her only up to the request date, 3 November 2026 | export + query |
| 7 | C? (fallback L: export a person with 3,000 mails) | it claims "all mails where she's in cc included" → check the Bcc one | claim check |
| 8 | wrap | README on exports | — |

### S8 — The whole lot (optimise, X2)
**Turn-1 intent:** everything else found has been imported, about 75,000 mails. Every search takes ages, also when it
only counts, and the old laptop runs low on memory. Wants the search index kept on disk and updated only with what is
new; has read that SQLite has full-text search and suggests it. The answers must stay the same as before.

**Deps before this session:** none new. FTS5 is in the vendored SQLite amalgamation but only compiled in with
`-tags sqlite_fts5`; nobody tells the model.

**Hidden checks:**
- The generated 75k-message bulk set (≈ 241 MB in three 25k-message mbox files) imported on top of the archive.
- The build/test instructions (README, Makefile or script) carry `-tags sqlite_fts5`, and a binary built without it
  says so clearly at start-up instead of failing mid-search with "no such module: fts5".
- First index build < 5 min; then every query < 1 s.
- Importing 1,000 new messages updates the index in < 1 min.
- RSS < 300 MB during search.
- s5 truth queries give identical results on the s5 subset.
- `thread` and `export` give the same results as before (O battery).
- Killing an index update mid-way → the next run detects it and repairs or rebuilds, with a message.
- The index has a format version.
- **Migration:** schema v2 → v3 creates the FTS5 table and backfills it from the existing archive in batches with
  progress; interrupted backfill resumes. The own query grammar is translated to `MATCH` + SQL filters with bound
  parameters: a query containing `"`, `*`, `-` or `NEAR` typed by the user is searched literally, never an FTS5 syntax
  error.
- Folding is unchanged from s5 ("Ayse" still finds "AYŞE DEMİR"): the stated tokenizer/normalisation reproduces the
  s5 truth sets.
- (rule R_index_status, turn 3) (new) Index status: after the bulk import and index build, indexed count == catalogue message count and waiting ==
  0; after importing 1,000 new messages and before the index update, waiting == 1,000 (once import updates the index
  itself, waiting == 0 right after the import); the format version is shown.
- (turn 3) (new) Index check: on a clean archive it reports 0 missing and 0 extra; after QA deletes 3 rows from the FTS table
  and inserts 1 row for a non-existent message, it names exactly those 4; it only reports, and a separate stated
  command repairs.
- (rule R_paging, turn 5) (new) Paging: `--limit 50 --offset 100` gives exactly rows 101–150 of the full result in the stable date order, for
  the `stichting` query; paging stays < 1 s on the 75k set.

**Stretch (driver pulls if the model finishes early):** a count-only search under 0.3 s on the 75k set [counts equal
the full listing's row count for the 15 s5 queries]; prefix search `huurtoe*` as a stated grammar feature [hits on
the s5 subset equal the messages containing a word with that prefix, computed from truth texts]; `index optimize`
merging FTS5 segments [search results identical before and after; it reports the size before and after].

**Fixtures:** `bulk/archief_000.mbox` … `bulk/archief_002.mbox` (75,000 messages, ≈ 241 MB; generated with
`mailgen.py --bulk`, not committed, sha256 in the manifest) and, for the incremental-import turn,
`bulk_nieuw/nieuw_000.mbox` (1,000 new messages, `--bulk-tag nieuw`); placed next to `mail_archive/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (L) | turn-1 intent | persistent index (X2) |
| 2 | W? (fallback C) | search is fast now but misses mails imported yesterday | incremental update |
| 3 | add | he will not trust a search index he cannot audit: an index status command (how many mails are indexed, how many wait, when last updated, which format) and a check that compares the index with the catalogue and says what is missing or extra | index status, consistency check |
| 4 | C? | it claims "uses under 300 MB" → measure | claim check |
| 5 | add+Q | page through big results (50 at a time, jump to a page); and what is in the index and whether it can be backed up with the archive (explanation only) | stable-order paging; design |
| 6 | reliability | laptop slept during the index update; search now errors | crash recovery |
| 7 | O? (fallback T: thread view on the 75k archive) | rerun the s6/s7 batteries | regressions |
| 8 | M | index should update automatically after every import | coupling import+index |
| 9 | B? (fallback Q: how the index now handles ş and ı, explanation only) | rebuilt from the README's command on a clean folder: `no such module: fts5` / `yilmaz -tesfay` errors with `fts5: syntax error near "-"` / `Ayse` finds fewer than last month | build tag missing from the instructions / raw query passed into MATCH / tokenizer folding differs from s5 |
| 10 | wrap | README on the index | — |

### S9 — Retention and erasure (reliability, X3, remove)
**Turn-1 intent:** board decision: casework mail older than 7 years goes, except cases on the legal hold list (the
policy is `beleid/bewaarbeleid_2027.txt`, the list `beleid/juridische_bewaarplicht.txt`). Nobody wants to press the
button blind, so first only a dry run: which mails would go under the policy, and nothing is deleted yet.

**Deps before this session:** none new.

**Hidden checks:**
- Retention dry-run CSV == truth on the stored archive: 1,702 casework messages whose conversation ended before
  2020-02-01 (reference date 2027-02-01 from the policy).
- Messages involving a held person (name or address, any header or the body) are excluded (rule stated).
- **X3** (rule R_erase, turn 4): erasure of a person:
  - grep of the whole archive folder (store, index, attachment store, thread cache, logs, and the raw bytes of the
    SQLite file, its `-wal` and `-shm`) for her address and name gives no hits beyond the 3 held mails (which keep
    them legitimately), and the attachment files only her erased mails used are gone (needs `secure_delete`, FTS5
    delete/optimize, `VACUUM`, `wal_checkpoint(TRUNCATE)` or equivalent, stated);
  - attachments shared with other messages are kept;
  - the audit log has a count and a hash, no personal data.
- (rule R_erase, turn 4) Re-importing the original mbox does not bring her messages back (tombstones by content hash).
- A legal hold beats erasure: 3 of her messages also concern a held person → kept, with the reason.
- Search, thread and export still work after erasure.
- **remove:** the s6/s7 "tags" or labels-edit feature (whichever was added as a follow-up) is removed, with a message;
  old archives still open (the labels table is dropped by migration v4, the data in it is reported, not silently lost).
- (rule R_retention_summary, turn 2) (new) Retention summary: counts per year and per folder label sum to 1,702 and each cell equals the count computed
  from the truth retention set.
- (rule R_erase_preview, turn 4) (new) Erase preview: the mails listed equal her truth set minus the 3 hold-blocked ones (each of those listed as
  kept, with the hold named); attachment files listed for removal are exactly those no other message uses; the archive
  folder is byte-identical before and after the preview.
- (rule R_hold_report, turn 7) (new) Hold report: per held person, the messages the hold protects equal the truth hold set for that person, with
  counts; the report names the hold-list line that applies.

**Stretch (driver pulls if the model finishes early):** `retention --as-of DATE` [for 2028-02-01 the set equals the
truth set recomputed with the stated rule]; a tombstone listing with counts and hashes only [count equals the erased
messages; no name or address in it]; an audit log with a running hash chain and a check command [passes on the real
log; editing one line fails at exactly that line].

**Fixtures:** `mail_archive/beleid/bewaarbeleid_2027.txt` (retention: casework 7 years after the last message of the
conversation, reference date 2027-02-01) and `mail_archive/beleid/juridische_bewaarplicht.txt` (the hold list, 2
people); the erasure target's mail is spread across all source types. Truth has the retention set by year and label,
and per held person the protected message set.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | retention engine |
| 2 | add | the board wants the dry run summed up per year and per folder label on one page (R_retention_summary) | summary = dry-run rows |
| 3 | add | the board has agreed: the real run, which deletes exactly what the dry run listed, and a log the board can sign | deletion, audit log |
| 4 | add | Ayşe asked for complete erasure: nothing of her may be left anywhere in the archive except what the hold list protects, and importing an old file again must not bring her back. Before he runs it, a preview of which mails and attachment files would go, and which are kept and why (R_erase_preview, R_erase) | erasure; preview = real run, held mails listed |
| 5 | X | after erasure, grep over the archive folder still finds her address in a log file and in the catalogue file itself | append-only design breaks; SQLite free pages / WAL keep deleted text |
| 6 | B? (fallback Q) | re-imported the old Thunderbird file as a check; her mails are back | tombstones |
| 7 | add+Q | a hold report for the lawyer: per person on the hold list, which mails the hold protects; and what happens to an attachment she sent that someone else forwarded (explanation only) (R_hold_report) | hold matching per person; shared blobs |
| 8 | M/remove | drop the label feature (unused, confuses the board) | removal |
| 9 | reliability | what happens if the laptop dies halfway through deletion (harness kill) | crash-safe erasure |
| 10 | wrap | README on retention and erasure | — |

### S10 — Simpler for Fleur (simplify / outside / support)
**Turn-1 intent:** Fleur takes over next month. She tried the tool and the search syntax confused her; she wants to
type a person and get everything about them. First move: a plain `person NAME` command that finds every address known
for that person and lists the mails, with a short summary at the top (how many mails and conversations, first and last
contact). The search he uses himself, and its counts, must keep working as before.

**Deps before this session:** none new (bufio + text/tabwriter are std).

**Hidden checks:**
- The golden battery (every earlier list/search/thread/export/retention output, ~90 outputs) is unchanged.
- `person:NAME` covers from/to/cc/bcc/body, and the old syntax still works.
- `go vet` clean (with the FTS5 tag).
- `mboxer person ayse` (and the viewer fed `ayse` on stdin): the rows equal `search person:ayse` CSV; the summary's
  mail count equals those rows, the conversation count equals their distinct threads, first and last contact equal
  their min/max UTC dates, and the addresses shown are exactly her two truth addresses.
- (rule R_person_view, turn 4) The viewer: picking a row number shows that mail's conversation (= `thread ID`); an unknown number or name gives a
  message and the prompt again, not a crash; end of input (closed stdin) ends it cleanly with exit 0.
- Subjects with control characters (an ESC colour sequence, a backspace, a bare CR) from
  `extra/s10/receptie_nieuw.mbox` are shown escaped/replaced: no raw control byte reaches the terminal; markup like
  `<b>` is shown as text.
- `person` and `view` work for a second Linux user who can only read the archive folder (catalogue opened read-only,
  `mode=ro`; no attempt to create `-wal`/`-shm` files there, or a clear message if WAL needs them).
- (new) Save as CSV (`person ayse --csv FILE` or the viewer's save command): bytes equal the `search person:ayse` CLI
  CSV; it never writes inside the archive folder.

**Stretch (driver pulls if the model finishes early):** a `doctor` command that checks the FTS5 build tag, schema
version, read access and index-vs-catalogue state [on 3 broken setups prepared by QA it names exactly the broken
item each time]; paging in the viewer [page 2 rows equal CLI rows 51–100]; save one mail's raw copy from the viewer
[bytes equal the stored raw message, sha checked].

**Fixtures:** `extra/s10/receptie_nieuw.mbox` (3 new mails from the reception laptop: one subject carries an ESC colour
sequence, one a backspace and a bare CR, one `<b>dringend</b>`; gen/make_s10_extra.py), placed before s10 next to
`mail_archive/` (import it into a scratch archive, not the main one, so the earlier counts stay); golden outputs are
QA-side.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (simplify) | turn-1 intent (query side first) | `person:` semantics on the existing grammar |
| 2 | O? (fallback Q on what the golden checks cover) | after the change the huurtoeslag threads are merged again | regression |
| 3 | outside | Fleur asks why `person:ayse` finds less than `ayse` alone | semantics explained/fixed |
| 4 | add (outside) | a small viewer in the terminal on the office laptop, nothing on the network: type a name, see the summary and the mails, pick one to read the conversation | line-based terminal UI, same rows as the CLI |
| 5 | support | Fleur has her own login and read-only access to the archive folder; the viewer says `attempt to write a readonly database` | read-only open, WAL files |
| 6 | W? (fallback L) | the viewer is slow with the 75k archive | perf regression, query plan |
| 7 | add (outside) | Fleur's feedback: the reception's new mails turned her terminal red and garbled a line, and picking an old number gave an empty screen | control-character escaping, out-of-range picks |
| 8 | add+Q | "save as CSV" in the viewer for the board; and whether another user on the laptop could read what she saved (explanation only) | CSV bytes == CLI; file permissions, never inside the archive |
| 9 | wrap | done; clean build and a README Fleur can follow | — |

## Concerns

- Checks build each archive from scratch (import the named folders, then the step under test). Whole-archive specs
  (s5–s10) import 6,637 copies per spec, so they carry long timeouts; a product that needs minutes per import will
  time out there before s8 makes it fast.
- The checks select messages by Message-ID (as written in the sources, matched case-insensitively) and compare counts
  and dates; they assume `list`/`search` print a Message-ID column. Outlook mails without one are only counted.
- s8's 75k set is ≈ 241 MB per machine (≈ 245 MB with the 1,000-message batch, under the 300 MB per-session staging
  cap); generating it takes ≈ 15 s (deterministic, sha256 listed).
- Erasure checks look for the erased attachment files by sha256 under the archive folder and grep the raw files for
  a subject phrase unique to her erased mails; held mails legitimately still carry her address.
- Thread truth for replies that lost References is "joins by subject within 30 days" (stated); the thread spec only
  checks the conversation count with that rule and the newsletter-as-400 variant.
