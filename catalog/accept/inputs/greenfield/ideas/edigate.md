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
| 2 | **The D96A directory: IFTMIN** (add) | load segments/composites/codes, validate IFTMIN structure and elements | missing BGM, 10 DTM, XYZ, 78-char text, letter in weight, NAD XX | `directories/D96A/`, `interchanges/inbound/20250304/`, `notes/coded_elements.txt` | B group repeats, Q code lists checked | none new |
| 3 | **Partner guides on top** (add, X3 planted) | her YAML guides: restricted codes, mandatory-in-guide, max repeats, not used | 8 rule hits; NRD-02 per message | `guides/`, `interchanges/inbound/20250305/` | B min per message, add rule ids | snakeyaml |
| 4 | **An error report people can act on** (add) | report with segment position, element and rule | FTX position 14 > 70; NRI-01 position 11 | none new | Q wording, add email-ready text | none new |
| 5 | **Release characters in free text** (fix, X1) | new partner's driver notes escape `'`, `+`, `:`; all flagged today | 8 files valid; texts intact | `interchanges/inbound/20250310/`, `notes/loughfreight_onboarding.txt` | B `??`, B `?` before `'` | none new |
| 6 | **Baltic Ro-Ro moves to D01B** (support, X2) | second directory, per-message version | D01B clean; ZZZZ flagged; old D96A still valid | `directories/D01B/`, `interchanges/inbound/20250317/`, `guides/BALTICRO_IFTSTA_D01B_v2.0.yaml` | B NAD group, Q guide per version | none new |
| 7 | **What changed in a partner's guide** (add) | diff two guide versions; impact on stored messages | added NRD-05/06, removed NRD-03, changed NRD-01; 2 newly failing, 2 newly passing | `guides/NORDLINE_IFTSTA_D96A_v4.0.yaml` | add impact list, Q semantic diff | none new |
| 8 | **Rules from guide files, sixty partners** (refactor, X3) | all 60 guides transcribed; replace hard-coded rule classes with an engine | 26 interchanges with partner-rule hits; s3 unchanged | `guides_all/`, `interchanges/inbound/20250324/` | O s3 results, Q rule kinds | none new |
| 9 | **D16B and UNOC for Alpentrans** (support) | third directory and syntax version 4, UNOC Latin-1; per-partner settings | UNOC clean; umlauts intact; UNOA lowercase flagged | `directories/D16B/`, `directories/service_V4/`, `interchanges/inbound/20250331/`, `notes/alpentrans_onboarding.txt` | B encoding, B charset per level | none new |
| 10 | **200 000 messages a day** (optimise) | a full day in one run: streaming, cached compiled guides | ≤ 120 s; 822 bad UNT counts found; small days unchanged | `interchanges/volume/20250407/` | L memory, O results changed | none new |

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
**Turn-1 intent:** the envelope gate runs; next it has to understand the messages. Validate Nordline's IFTMIN booking
messages against the D96A directory (`directories/D96A/`): segment order, groups and repeats, mandatory elements,
lengths, numeric fields, and the code lists for the coded elements on her list (`notes/coded_elements.txt`).

**Hidden checks:** six bad interchanges named with BGM, XYZ, 3035=XX, 4440 > 70, the numeric 6314; a correct IFTMIN
clean (each NAD/LOC starts a new group repetition).

**Fixtures:** `directories/D96A/`, `directories/service_V3/`, `interchanges/inbound/20250304/`, `notes/coded_elements.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | structure |
| 2 | B? | every correct IFTMIN fails "NAD at most 1" | group repetition |
| 3 | add | each finding names the element and the bad value (3035=XX, 4440 longer than 70) so she can paste it into an email | elements |
| 4 | Q | how to name a position (explain only) | report design |

### S3 — Partner guides on top (add, X3 planted)
**Turn-1 intent:** her guide files (`guides/*.yaml`, her own layout transcribed from the partners' PDFs): apply each
sender's guide on top of the standard: restricted code lists, elements mandatory in the guide, max repeats, segments
not used, lengths; each finding names the guide rule id.

**Hidden checks:** rule hits BRL-1, HH-3, NRD-01, NRD-03, NRD-04, NRI-01, NRI-02, NRI-04; no NRD-02 (one BM per
message is enough).

**Fixtures:** `guides/`, `interchanges/inbound/20250305/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | overlay |
| 2 | B? | NRD-02 fires on a status block without BM | per message |
| 3 | add | guide lookup by sender and message type | routing |
| 4 | Q | keep her YAML or switch formats (explain only) | ownership |

### S4 — An error report people can act on (add)
**Turn-1 intent:** operations and partners need a report per interchange: segment position in the message, segment
tag, element position and id, the rule (standard or guide rule id), and the value found, in plain sentences.

**Hidden checks:** NORD00106: segment 14 FTX over 70; NORD00400: NRI-01 at segment 11, value CA.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | report |
| 2 | Q | position counting from UNH (explain only) | convention |
| 3 | add | email-ready text per partner | output |

### S5 — Release characters in free text (fix, X1)
**Turn-1 intent:** Lough Freight's test messages (`interchanges/inbound/20250310/`, `notes/loughfreight_onboarding.txt`)
escape apostrophes, plus signs and colons in their driver notes; the partner says they are valid and ops says the tool
flags them all.

**Hidden checks:** all eight valid; values "DRIVER O'NEILL TO CALL AT GATE 3", "CHECK??", "CLAIM 2025/0419?" intact.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | release handling |
| 2 | B? | `??` before the terminator | escaping |
| 3 | add | a fuzz test over generated texts | robustness |

### S6 — Baltic Ro-Ro moves to D01B (support, X2)
**Turn-1 intent:** Baltic Ro-Ro switches IFTSTA to D01B on 17 March (`notes/balticro_migration.txt`, their guide 2.0):
load a second directory and pick it from each message's UNH; older D96A messages stay valid.

**Hidden checks:** BALT00603 flagged (ZZZZ); the other D01B messages clean; BALT00301 (D96A) still clean.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | directories |
| 2 | B? | D01B messages fail "NAD not allowed here" | structure per version |
| 3 | Q | guide versions per directory (explain only) | data |

### S7 — What changed in a partner's guide (add)
**Turn-1 intent:** Nordline sent IFTSTA guide v4.0 (`guides/NORDLINE_IFTSTA_D96A_v4.0.yaml`): what changed from v3.2
and which stored messages (`interchanges/inbound/20250305/`) would fail or stop failing under it.

**Hidden checks:** NRD-05, NRD-06 added, NRD-03 removed, NRD-01 changed; NORD00305 and NORD00306 newly failing,
NORD00300 and NORD00302 newly passing.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | diff |
| 2 | add | impact on stored messages | re-validation |
| 3 | Q | diff by rule id vs by content (explain only) | design |

### S8 — Rules from guide files, sixty partners (refactor, X3)
**Turn-1 intent:** she has now transcribed all 60 partners (`guides_all/`); rule kinds are hard-coded per partner in
places. Make every rule come from the guide files through one engine; a day with all 60 partners
(`interchanges/inbound/20250324/`) and everything earlier unchanged.

**Hidden checks:** 26 interchanges with partner-rule findings, rule ids named; s3 results unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | engine |
| 2 | O? | a s3 rule stopped firing | regression |
| 3 | Q | a new rule kind without code (explain only) | extensibility |

### S9 — D16B and UNOC for Alpentrans (support)
**Turn-1 intent:** Alpentrans connects with IFTSTA D16B, UNOC syntax version 4, Latin-1 text
(`notes/alpentrans_onboarding.txt`); directory and syntax level per partner; check characters against the level.

**Hidden checks:** Alpentrans clean, "MÜNCHEN" intact; IBERCARGO's UNOA message with lowercase/accents flagged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | third directory |
| 2 | B? | umlauts garbled | encoding |
| 3 | add | character set per syntax level | rule |

### S10 — 200 000 messages a day (optimise)
**Turn-1 intent:** a full day's volume (`interchanges/volume/20250407/`, 2 000 files, 200 000 messages) must validate in
one run in a couple of minutes: stream, compile guides once, keep memory flat.

**Hidden checks:** ≤ 120 s; the messages with a wrong UNT count found; earlier days unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | throughput |
| 2 | L? | heap grows with the day | streaming |
| 3 | wrap | README | — |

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
