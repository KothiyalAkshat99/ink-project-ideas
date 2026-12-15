# edigate — EDIFACT partner conformance gate for a freight forwarder (Java 21 / Maven, JUnit 5, picocli, SnakeYAML from s3, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#14`, audit verdict PASS) · **Domain:**
logistics EDI / UN/EDIFACT · **Depth:** 4/5 · **Card id:** `edigate`

**Persona:** Mirela Kovač, 38, EDI analyst at a fictional Hamburg freight forwarder (interchange id NORVALFWD) that
exchanges IFTMIN (booking instructions), IFTSTA (status) and DESADV (despatch advice) with about 60 carriers, hauliers
and shippers. Before EDI she wrote Java for the company's transport management system. Every partner's implementation
guide is a PDF with its own restrictions; she has started transcribing them into YAML files in a layout she designed.
Errors today surface only when a container goes missing. She is systematic, keeps a list of every partner quirk, and
wants an error message she can paste into an email to the partner.

**Why not an existing tool:** Bots and Smooks translate EDIFACT but do not check partner-specific guides; commercial
validators are priced per partner. She wants one offline Java CLI/library that knows the directories, reads her guide
files and says exactly which segment broke which rule.

## Stack

**Language / toolchain:** Java 21, Maven 3.9 in offline mode against a pre-filled local repository, JUnit 5. One
module, `edigate.jar` with a picocli main.

| Library | Why (one line) | From |
|---|---|---|
| info.picocli:picocli 4.7.6 | command line | s1 |
| org.junit.jupiter:junit-jupiter 5.11.3 (+ surefire 3.5.2, compiler 3.13.0, jar 3.4.2 plugins) | tests, build | s1 |
| org.yaml:snakeyaml 2.3 | her guide files | s3 |

XML directory definitions are read with the JDK's own parser (`javax.xml`).

**Kept hand-written (the measurable core):** the tokenizer (UNA, release character, segment terminators followed by
line breaks), envelope checks, the directory loader, structure matching with groups and repeats, element checks
(mandatory, length, numeric, code lists), the guide overlay, the error report, guide diff with impact, syntax levels,
the streaming validator.

**System libraries / packages:** OpenJDK 21 and Maven (not on jade: `jade_ok: false`). **Size:** ~/.m2 ≈ 60 MB, target
≈ 15 MB; her files 3.5 MB plus a 53 MB volume day in s10.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Maven `-o` with a filled local repository; needs a JDK host (not jade) |
| Run offline | PASS | files in, text out |
| Assets obtainable | PASS | **real** UN/EDIFACT directory definitions D96A, D01B, D16B and service segments as XML (php-edifact/edifact-mapping, LGPL-3.0, derived from the UNECE directories; UNECE's own download site refused automated access); interchanges and guides synthetic; truth from a Python reference validator (`gen/edi.py`) |
| Testable objectively | PASS | interchange references, rule ids, segment positions |
| Size | PASS | committed ≈ 8 MB; the 200 000-message day is regenerated |
| Growth | PASS | envelope → directory → guides → report → escaping → second directory → guide diff → rule engine → third directory + charset → volume |

## Assets

**Where the persona keeps it:** `interchanges/inbound/<yyyymmdd>/` (one file per interchange as received),
`directories/` (directory definitions), `guides/` (her YAML transcriptions; `guides_all/` once all 60 are done),
`notes/` (onboarding notes).
**Local set:** `assets/edigate/`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `directories/D96A|D01B|D16B/` (segments.xml, codes.xml, iftmin.xml, iftsta.xml, desadv.xml), `directories/service_V3|V4/segments.xml` | **real** directory content (UN/EDIFACT, UNECE) via php-edifact/edifact-mapping commit c875cda (LGPL-3.0, licence file shipped) | 3.4 MB | s2–s10 |
| `interchanges/inbound/20250303/` (30 interchanges, 54 messages; UNA files, newline-separated files, four broken envelopes) | synthetic | 30 KB | s1 |
| `interchanges/inbound/20250304/` (12 NORDLINE IFTMIN interchanges, six with planted standard errors) | synthetic | 15 KB | s2, s4, s10 |
| `guides/*.yaml` (Nordline IFTSTA v3.2 and v4.0, Nordline IFTMIN, Baltic Ro-Ro IFTSTA D96A 1.4 and D01B 2.0, Hanse Haulage DESADV) and `interchanges/inbound/20250305/` (28 interchanges, eight guide violations) | synthetic, her YAML layout | 30 KB | s3, s4, s6, s7 |
| `interchanges/inbound/20250310/` + `notes/loughfreight_onboarding.txt` (free text with escaped `'`, `+`, `:`, `?`) | synthetic | 8 KB | s5 |
| `interchanges/inbound/20250317/` + `notes/balticro_migration.txt` (D01B) | synthetic | 8 KB | s6 |
| `guides_all/` (60 partner guides) + `interchanges/inbound/20250324/` (60 interchanges) | synthetic | 60 KB | s8 |
| `interchanges/inbound/20250331/` (ISO-8859-1, UNOC:4, D16B) + `notes/alpentrans_onboarding.txt` | synthetic | 6 KB | s9 |
| `interchanges/volume/20250407/` (2 000 files, 200 000 messages, 822 with a wrong UNT count) | synthetic, regenerated, not committed | 53 MB | s10 |
| `check_inputs/broken_release.edi` | synthetic, never staged | 1 KB | s1 |
| `truth/edigate.json` | `gen/edi.py` reference validator | 60 KB | all |

## Product thinking

**Vision.** Every inbound interchange is checked on arrival against the standard and the sender's own guide, and the
partner gets a precise, quotable error; changing a guide shows its impact before it goes live.

**Who uses it and why.** Mirela runs it on each day's folder; operations reads the daily reject list; partners get
the error reports; onboarding uses the guide diff.

**Core domain model.** `Interchange` (separators, syntax level, UNB, messages), `Message` (type, directory, segments
with positions), `Directory` (segments, composites, codes, message structures), `Guide` (partner, message, directory,
rules with ids), `Finding` (position, segment, element, rule, text).

**Hard technical cores.** A tokenizer that respects the release character in all positions; group matching with
repeats; element addressing; guide rules that count per message; three directories with different structures; syntax
level character sets and ISO-8859-1; streaming 200 000 messages with cached compiled guides.

**Done at month 10.** Daily validation for all partners, guides as data, three directories, quotable reports, a guide
diff, and a run over a full day well under two minutes.

**Prompt guards.** Files in the project folder; Maven offline; no network. Prompts quote what Mirela sees (a raw
segment, a partner's email, a line of the guide PDF), never truth. The guide YAML layout is hers; the model may
propose changes but must keep reading her files.

**Planted clashes (X):**
- **X1 (s1 → s5): splitting on the terminator.** A tokenizer that splits on `'` first breaks when free text holds
  `?'`; Lough Freight's notes bring exactly that.
- **X2 (s2 → s6): one directory.** s2's natural design hard-wires D96A; Baltic Ro-Ro's D01B puts NAD inside a group.
- **X3 (s3 → s8): rules as classes.** Four partners' rules are easy to hand-code in s3; sixty partners' guide files
  need a rule engine.

**Test surface (GUESSES until built):** `edigate envelope PATH`, `edigate validate PATH --directories D [--guides G]`,
`edigate report FILE ...`, `edigate dump FILE`, `edigate guide-diff OLD NEW --impact DIR`; `mvn -o test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Tokenizer and envelope** (add) | read interchanges (UNA, separators, release char), segment tree, UNB/UNH/UNT/UNZ checks | four broken envelopes named; UNA and newline files fine | `interchanges/inbound/20250303/` | B newline after `'`, B UNA, add per-file summary | picocli, junit-jupiter |
| 2 | **The D96A directory: IFTMIN** (add) | validate Nordline's IFTMIN against the D96A message structure: segments, groups, order, repeats | missing BGM, 10 DTM, XYZ, 78-char text, letter in weight, NAD XX | `directories/D96A/`, `interchanges/inbound/20250304/`, `notes/coded_elements.txt` | B group repeats, add element checks, add code lists | none new |
| 3 | **Partner guides on top** (add, X3 planted) | apply each sender's guide from her YAML files on top of the standard, naming the rule id | 8 rule hits; NRD-02 per message | `guides/`, `interchanges/inbound/20250305/` | B min per message, add senders without a guide, add a check of the guide files | snakeyaml |
| 4 | **An error report people can act on** (add) | report with segment position, element and rule, for standard and guide findings | FTX position 14 > 70; NRI-01 position 11 | none new | Q wording, add email-ready text, add the day's reject list | none new |
| 5 | **Release characters in free text** (fix, X1) | new partner's escaped driver notes are all flagged; get them read, with a readable segment dump | 8 files valid; texts intact | `interchanges/inbound/20250310/`, `notes/loughfreight_onboarding.txt` | B `??`, B `?` before `'`, add escaping hint, add list of driver notes | none new |
| 6 | **Baltic Ro-Ro moves to D01B** (support, X2) | load D01B next to D96A so Baltic Ro-Ro's new messages validate; old ones stay valid | D01B clean; ZZZZ flagged; old D96A still valid | `directories/D01B/`, `interchanges/inbound/20250317/`, `guides/BALTICRO_IFTSTA_D01B_v2.0.yaml` | B NAD group, add switch date per partner, add directory comparison, Q guide per version | none new |
| 7 | **What changed in a partner's guide** (add) | what changed between two versions of a partner's guide | added NRD-05/06, removed NRD-03, changed NRD-01; 2 newly failing, 2 newly passing | `guides/NORDLINE_IFTSTA_D96A_v4.0.yaml` | add impact on stored messages, add trial period, Q semantic diff | none new |
| 8 | **Rules from guide files, sixty partners** (refactor, X3) | all 60 guides transcribed; replace hard-coded rules with one engine | 26 interchanges with partner-rule hits; s3 unchanged | `guides_all/`, `interchanges/inbound/20250324/` | O s3 results, add rule listing, refactor shared rules, Q rule kinds | none new |
| 9 | **D16B and UNOC for Alpentrans** (support) | third directory and syntax version 4: Alpentrans's first day read and validated | UNOC clean; umlauts intact; UNOA lowercase flagged | `directories/D16B/`, `directories/service_V4/`, `interchanges/inbound/20250331/`, `notes/alpentrans_onboarding.txt` | B encoding, add characters per level, add settings per partner | none new |
| 10 | **200 000 messages a day** (optimise) | a full day of 200 000 messages in one run in a couple of minutes | ≤ 120 s; 822 bad UNT counts found; small days unchanged | `interchanges/volume/20250407/` | L memory, add per-partner day page, add only-new-files runs, O results changed | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Tokenizer and envelope (add)
**Turn-1 intent:** partner errors only surface when a container goes missing, so Mirela starts `edigate`, a Java CLI
that will check every inbound EDIFACT interchange against the directories and her partner guides. First move: read the
interchanges (UNA service string or default separators, the release character) and check the envelope references and
counts over one day's inbound folder. Maven runs offline; picocli and JUnit 5 are in the local repository.

**Deps before this session:** picocli 4.7.6, junit-jupiter 5.11.3 + Maven plugins.

**Hidden checks:** BALT00008 (UNZ count), HANS00015 (no UNZ), ALPE00023 (UNT count), DUNE00027 (UNT reference) named;
BALTICRO's UNA files and HANSEHAUL's one-segment-per-line files clean; a file ending in `?` does not crash.

**Fixtures:** `interchanges/inbound/20250303/`; check-only `check_inputs/broken_release.edi`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | tokenizer + envelope |
| 2 | B? | HANSEHAUL files all fail | line breaks after terminators |
| 3 | add | summary per day | report |
| 4 | Q | UNA when it repeats the defaults (explain only) | design |

### S2 — The D96A directory: IFTMIN (add, X2 planted)
**Turn-1 intent:** the envelope gate runs; next it has to understand the messages, because a booking with a piece
missing still gets through. Validate Nordline's IFTMIN booking messages (`interchanges/inbound/20250304/`) against the
message structure in the D96A directory (`directories/D96A/`): which segments and groups may come, in which order,
which are mandatory and how often each may repeat. Elements inside the segments come later.

**Hidden checks:** (rule, turn 4, once element and code checks are asked) six bad interchanges named with BGM, XYZ, 3035=XX, 4440 > 70, the numeric 6314; a correct IFTMIN
clean (each NAD/LOC starts a new group repetition).

**Fixtures:** `directories/D96A/`, `directories/service_V3/`, `interchanges/inbound/20250304/`, `notes/coded_elements.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | structure |
| 2 | B? | every correct IFTMIN fails "NAD at most 1" | group repetition |
| 3 | add | inside the segments: mandatory elements, lengths and numeric fields from the directory, each finding with the element and the bad value (a free text over 70 characters, a letter in a weight) | elements |
| 4 | add | the code lists, for the coded elements on her list (`notes/coded_elements.txt`): an unknown party code XX is named with its element | codes |
| 5 | Q | how to name a position (explain only) | report design |
| 6 | wrap | README: what is checked against the directory | — |

### S3 — Partner guides on top (add, X3 planted)
**Turn-1 intent:** the standard lets through what a partner's own guide forbids. Her guide files (`guides/*.yaml`, her
own layout, transcribed from the partners' PDFs) hold those rules: apply each sender's guide on top of the standard to
a day's messages (`interchanges/inbound/20250305/`), and name the guide's own rule id in the finding.

**Hidden checks:** rule hits BRL-1, HH-3, NRD-01, NRD-03, NRD-04, NRI-01, NRI-02, NRI-04; (rule, turn 2) no NRD-02 (one BM per
message is enough).

**Fixtures:** `guides/`, `interchanges/inbound/20250305/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | overlay |
| 2 | B? | NRD-02 fires on a status block without BM | per message |
| 3 | add | a check of her guide files before they are used: an element the directory does not have, a code not in the directory's list, a rule id used twice or a misspelt key, named by file and rule (no spec) | guide check |
| 4 | add | senders or message types without a guide are checked against the standard only and listed with their message counts over a folder of days, so she knows which PDF to transcribe next (no spec) | guide coverage |
| 5 | Q | keep her YAML or switch formats (explain only) | ownership |
| 6 | wrap | README: the guide files | — |

### S4 — An error report people can act on (add)
**Turn-1 intent:** operations and partners need a report per interchange they can act on. For each finding, whether it
comes from the standard (structure, element lengths, numbers, code lists) or from a guide rule: segment position in
the message, segment tag, element position and id, the rule, and the value found, in plain sentences.

**Hidden checks:** NORD00106: segment 14 FTX over 70; NORD00400: NRI-01 at segment 11, value CA.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | report |
| 2 | Q | position counting from UNH (explain only) | convention |
| 3 | add | email-ready text per partner | output |
| 4 | add | the day's reject list for operations: one line per rejected message with partner, message reference, what it is about (booking or shipment number) and the first reason (no spec) | reject list |
| 5 | wrap | README: reports | — |

### S5 — Release characters in free text (fix, X1)
**Turn-1 intent:** Lough Freight's first day of test messages (`interchanges/inbound/20250310/`,
`notes/loughfreight_onboarding.txt`) is flagged from end to end, and the partner says every file is valid: their
driver notes escape apostrophes, plus signs and colons. Find out who is right and get the files read properly; she
checks by printing a file's segments with the notes as readable text.

**Hidden checks:** all eight valid; values "DRIVER O'NEILL TO CALL AT GATE 3", "CHECK??", "CLAIM 2025/0419?" intact.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | release handling |
| 2 | B? | `??` before the terminator | escaping |
| 3 | add | the opposite case: a partner who forgets to escape. When a stray segment looks like the rest of a cut text, the finding says so and shows how the text should have been written, ready for the email (no spec) | escaping hint |
| 4 | add | operations want the driver notes of a day as one list: partner, shipment reference, readable text, searchable by a word such as SEAL (no spec) | notes list |
| 5 | T | a fuzz test over generated texts | robustness |
| 6 | wrap | README: free text | — |

### S6 — Baltic Ro-Ro moves to D01B (support, X2)
**Turn-1 intent:** Baltic Ro-Ro moved IFTSTA to D01B on 17 March (`notes/balticro_migration.txt`, their guide 2.0),
and the tool knows only D96A. Load the D01B directory next to it so that their new messages
(`interchanges/inbound/20250317/`) validate; their older D96A messages stay valid.

**Hidden checks:** BALT00603 flagged (ZZZZ); the other D01B messages clean; BALT00301 (D96A) still clean.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | directories |
| 2 | B? | D01B messages fail "NAD not allowed here" | structure per version |
| 3 | add | a switch date per partner: a Baltic Ro-Ro message dated after 17 March that still comes in D96A is reported as late in the old version, one dated before is fine (no spec) | cut-over |
| 4 | add | other partners will follow: a comparison of two directories for one message type (groups, segments, repeats, element lengths), limited on request to the segments a partner really sends (no spec) | directory comparison |
| 5 | Q | guide versions per directory (explain only) | data |
| 6 | wrap | README: directories and versions | — |

### S7 — What changed in a partner's guide (add)
**Turn-1 intent:** Nordline sent IFTSTA guide v4.0 (`guides/NORDLINE_IFTSTA_D96A_v4.0.yaml`) and, as always, no list
of changes. Before she answers them she wants to see what changed from v3.2, rule by rule.

**Hidden checks:** NRD-05, NRD-06 added, NRD-03 removed, NRD-01 changed; (rule, turn 2) NORD00305 and NORD00306 newly failing,
NORD00300 and NORD00302 newly passing.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | diff |
| 2 | add | what it would mean: which stored messages (`interchanges/inbound/20250305/`) would newly fail or stop failing under v4.0, and by which rule | re-validation |
| 3 | add | a trial period for a new guide: until its go-live date the old version decides, and findings of the new one are listed apart as "coming", so Nordline can be warned in time (no spec) | go-live date |
| 4 | Q | diff by rule id vs by content (explain only) | design |
| 5 | wrap | README: a new guide version | — |

### S8 — Rules from guide files, sixty partners (refactor, X3)
**Turn-1 intent:** she has now transcribed all 60 partners (`guides_all/`), and rule kinds are still hard-coded for
the first partners in places. Make every rule come from the guide files through one engine, and run the day with all
60 partners (`interchanges/inbound/20250324/`) through it.

**Hidden checks:** 26 interchanges with partner-rule findings, rule ids named; s3 results unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | engine |
| 2 | O? | a rule of the first four guides stopped firing | regression |
| 3 | add | a rule sheet per partner for onboarding: every rule in plain words ("at most 2 LIN per message"), and over the stored days how often each one fired or never did (no spec) | rule sheet |
| 4 | M | many of the 60 guides repeat the same rules: a guide can build on a shared one and override or drop a rule, her existing files still read as they are, same findings (no spec) | shared guides |
| 5 | Q | a new rule kind without code (explain only) | extensibility |
| 6 | wrap | README: rule kinds | — |

### S9 — D16B and UNOC for Alpentrans (support)
**Turn-1 intent:** Alpentrans (road, DE/AT/CH/FR) connects on 31 March with IFTSTA in directory D16B, UNOC syntax
version 4; the files are ISO-8859-1. Get their first day (`interchanges/inbound/20250331/`) read and validated against
`directories/D16B/`.

**Hidden checks:** Alpentrans clean, "MÜNCHEN" intact; (rule, turn 3) IBERCARGO's UNOA message with lowercase/accents flagged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | third directory |
| 2 | B? | umlauts garbled | encoding |
| 3 | add | each syntax level allows its own characters: lowercase or accents in a UNOA interchange are reported with element and character | rule |
| 4 | add | settings per partner, as the onboarding note asks (`notes/alpentrans_onboarding.txt`): directory, syntax level and version expected from each partner, and a message that arrives in another one is reported as such (no spec) | partner settings |
| 5 | wrap | README: syntax levels, partner settings | — |

### S10 — 200 000 messages a day (optimise)
**Turn-1 intent:** the company wants every message checked on arrival, and a full day's volume
(`interchanges/volume/20250407/`, 2 000 files, 200 000 messages) takes far too long. It must validate in one run in a
couple of minutes, with the same findings.

**Hidden checks:** ≤ 120 s; the messages with a wrong UNT count found; earlier days unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | throughput |
| 2 | L | memory grows with the day: it should stay flat whatever the number of files | streaming |
| 3 | add | files arrive all day: a run checks only what is new since the last one, and an interrupted run carries on where it stopped (no spec) | incremental runs |
| 4 | add | one page per day for operations: per partner the interchanges, messages, rejects and the three most frequent reasons, compared with the day before (no spec) | day page |
| 5 | wrap | README | — |

## Concerns

- **Directory source:** UNECE's site returned 403 to automated downloads; the XML comes from an LGPL-3.0 project that
  derives it from the UNECE directories (facts of the standard). The XML layout (maxlength only, no fixed/variable
  length marker) is what the product reads; the persona treats `directories/` as her reference set.
- **Truth comes from one reference validator** (`gen/edi.py`); planted errors were chosen to be unambiguous (the
  unknown segment XYZ also produces follow-on structure errors in a greedy matcher; specs only require the file and
  XYZ to be named).
- **jade_ok false:** JDK 21 + Maven are needed.
- **No remove beat** in the source arc; non-add sessions: s5 fix, s6/s9 support, s8 refactor, s10 optimise.
- **No fix presumes a bug:** s5 brings a new partner's data and their claim.
