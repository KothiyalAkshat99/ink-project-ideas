# otsift — substation control commands in DNP3 and IEC 104 captures, reconciled against approved switching orders (Rust 1.100, hand-written pcapng/TCP/DNP3/IEC 104 decoders, chrono from s1, serde_json from s8, offline, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#8` "otsift", audit verdict REWORK,
applied: the product is the reconciliation against switching orders, not another protocol parser or rule engine;
the H6 capture is 3 GB, not 20 GB) · **Domain:** OT security / power transmission operations · **Depth:** 4/5 ·
**Card id:** `otsift` · **Hard milestones:** H15@s3, H6@s4, H8@s6, H13@s8

**Persona:** Faisal Al-Mutairi, 34, OT security analyst in the cyber defence team of a transmission operator's
Central operating area in Riyadh (fictional, unnamed). He sits between the Area Control Centre (ACC), whose
front-end processors talk DNP3 to older substation RTUs and IEC 60870-5-104 to newer ones, and the compliance team
that answers the national OT cybersecurity controls (OTCC). He reads protocol captures in Wireshark all day, knows
the DNP3 application layer and the 104 ASDU types by heart, and has written Python/Scapy scripts for years; he is
writing Rust because the team's capture appliance will run this unattended on files from anywhere. What started it:
on Sunday 2 November an operator tripped the 380 kV bus coupler at QASR-380 from the wrong HMI bay, and lining the
capture up against the paper switching orders took two people two days. He is precise about protocols and weak on
systems engineering: his scripts always read a whole pcap into memory, and he has never had to think about what a
truncated block or a lying length field does to a parser.

**Why not an existing tool:** Wireshark, Zeek (with the ICSNPP DNP3 and community IEC 104 analysers) and Suricata
(`dnp3_func`, `dnp3_obj`) decode both protocols and can alert on function codes. None of them knows what was
*approved*: switching orders with windows in local time, standing permissions for Sunday-to-Thursday working hours,
order steps that must follow each other, or whether the breaker actually moved afterwards. That reconciliation, with
every finding traceable to a frame and an order line, is what the team does by hand today.

## Stack

**Language / toolchain:** Rust 1.100.1 stable (edition 2021), cargo with `--offline` against a vendored
dependency set (`cargo vendor` into `vendor/`, `.cargo/config.toml` source replacement). One binary `otsift`.

| Crate (pinned) | Why | From |
|---|---|---|
| `chrono =0.4.38` (`default-features = false, features = ["std"]`; + `num-traits 0.2.19`, build-dep `autocfg 1.3.0`) | AST (UTC+3, fixed offset) display, order windows, weekday rules | s1 |
| `serde =1.0.210` (derive), `serde_json =1.0.128` (+ `serde_derive 1.0.210`, `itoa 1.0.11`, `ryu 1.0.18`, `memchr 2.7.4`, `proc-macro2 1.0.86`, `quote 1.0.37`, `syn 2.0.77`, `unicode-ident 1.0.13`) | the traced findings as JSON lines for the SOC's SIEM import | s8 |

**Kept hand-written (the measurable core):** the pcapng and libpcap readers (both byte orders, unknown blocks,
truncation), Ethernet/802.1Q/IPv4/TCP decoding and per-flow reassembly with gap recovery, the DNP3 link layer (CRC
per block), transport and application layers (CROB g12v1, binary input events g2v2), the IEC 104 APCI/ASDU decoder
(C_SC/C_DC, M_DP_TB_1, C_CS_NA_1, CP56Time2a), the order-sheet reader, the `.sol` order language (lexer, parser,
errors with line:column), the reconciliation engine, position state, provenance, clock correction. No pcap, nom or
protocol crates: the team wants to read every byte path.

**Architecture:** a streaming pipeline: block reader → frame decoder → flow table (bounded reassembly buffers) →
protocol decoders → event stream (controls, answers, indications) → reconciler fed by an order model. Nothing keeps
whole captures in memory.

**System libraries:** none. **Size:** vendor ≈ 25 MB at s8, `target/` ≈ 300 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Rust 1.100.1 on jade (x86_64 only, enough); vendored crates |
| Run offline | PASS | files in, text/JSON out |
| Assets obtainable | PASS | every capture is written by `gen/build_all.py` with a hand-written pcapng/pcap writer; DNP3 and IEC 104 framing follow the public layouts; utility, substations and people are fictional |
| Testable objectively | PASS | the generator knows every control it planted and applies Faisal's written rules (`notes/reconcile_rules.txt`) for truth; an independent decoder was run over the captures while carding |
| Size | PASS | 4.6 MB committed; the s4 capture (2.87 GB) is generated on the machine |
| Growth | PASS | timeline → reconcile → hostile input → 3 GB streaming → state → order language → legacy formats → provenance → removal → clock repair |

## Assets

**Where the persona keeps it:** `captures/` (from the ACC SPAN box and substation TAPs; `captures/big/` in s4),
`config/` (the SCADA team's point list exports, the OTCC mapping), `orders/sheets/` (typed switching orders),
`orders/standing/`, `orders/sol/` (from s6), `docs/`, `notes/`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| ACC SPAN captures, Sunday 2 Nov and Friday 7 Nov (DNP3 to QASR-380, IEC 104 to NAKHEEL-132) | generated (CC0) | 2.8 MB | s1, s2, s5, s6, s8, s9 |
| Point list, OTCC mapping, position indication limits | generated (CC0) | 3 KB | s1, s5 |
| Typed switching orders (Arabic/English headers), standing permission, Faisal's reconcile rules, the incident email | generated (CC0) | 5 KB | s2 |
| Cut USB copy, 96-byte-snaplen TAP capture, field notes | generated (CC0) | 0.55 MB | s3 |
| 72-hour QASR-380 TAP capture (GOOSE multicast, two DNP3 masters, an IEC 104 link with a capture gap) | generated (CC0), not committed | 2.87 GB | s4 |
| Order language v1 spec; `.sol` order files; 12 Nov capture with an out-of-sequence step | generated (CC0) | 0.16 MB | s6 |
| WADI-132 classic pcap (nanosecond, VLAN, port 2405), new point list, WADI order | generated (CC0) | 0.45 MB | s7 |
| OMS go-live memo | generated (CC0) | <1 KB | s9 |
| NAKHEEL-132 TAP capture with a free-running clock, GPS field note | generated (CC0) | 0.39 MB | s10 |
| `check_inputs/hostile/` (16 hand-made hostile captures + 12 seeded byte-flip mutations, seed 1447) | generated, never staged | 0.2 MB | s3 |
| `check_inputs/bad_orders/` (10 `.sol` files, each with one first error) | generated, never staged | 4 KB | s6 |
| `truth/otsift.json` | generator | 16 KB | all checks |

## Product thinking

**Vision.** Every control that went from the ACC to a substation is accounted for: which approved order step it
executed, whether the outstation confirmed it, whether the equipment moved, and if not, a finding a compliance
officer can follow back to the exact frame and the exact order line.

**Who uses it and why.** Faisal and one colleague weekly on captures from the SPAN box; the ACC shift supervisor
reads the findings; compliance takes the monthly OTCC summary; SCADA engineering uses the timeline and state views
when an RTU misbehaves.

**Core domain model.**
- `Capture` (blocks, interfaces, time resolution, byte order), `Frame` (number, block offset, time, caplen/origlen).
- `Flow` (endpoints, reassembly state, gaps), `Control` (protocol, station, point, operation, select/execute,
  answer), `Indication` (position, time), `ClockSync` (capture time vs master time).
- `PointList` (station, protocol, address, control/position points, class), `Order` (number, station, window,
  steps with `after`), `StandingPermission` (days, hours, allowed operations), `Finding` (type, provenance).

**Hard technical cores.** Streaming reassembly that survives gaps and retransmissions; DNP3 CRC-checked framing;
resource-bounded parsing of hostile files; a small language with exact error positions over Unicode text; an order
matcher with windows across midnight in a fixed offset and a Sunday-to-Thursday week; provenance threaded through
reassembly (a control split across two segments has two frames); clock correction by interpolation.

**Place.** Riyadh shapes it in concrete ways: captures are UTC but orders, permits and reports are AST (UTC+3, no
DST), and a window like 20:00-00:30 crosses the date; standing permissions follow the Saudi working week (Sunday to
Thursday), so a Friday switching is out of window; order sheets are bilingual (Arabic station names and purposes,
which the order language must count by characters, not bytes); the monthly summary carries the compliance team's
OTCC control references; order numbers carry the Hijri year (SO-1447-…).

**Done at month 10.** `otsift` decodes pcapng and pcap captures of DNP3 and IEC 104 from SPAN ports and TAPs,
survives anything handed to it, streams multi-GB captures in bounded memory, reconciles every executed control
against typed sheets, `.sol` orders and standing permissions, checks confirmations and position feedback, corrects
drifting TAP clocks, and traces every finding to frames and order lines.

**Prompt guards.** Turn 1 names the files and says crates come from `vendor/` (no network). Prompts quote what
Faisal sees (a capture name, a Wireshark message, a line of a memo), never truth values or frame numbers.

**Planted clashes (X):**
- **X1 (s2 → s9): loose equipment matching.** In s2 Faisal asks for tags on typed sheets to be matched loosely
  ("C.B. 110", "CB110") and for a description-only step ("Feeder 1 breaker") to be resolved through the point list.
  In s9 the OMS issues every order with exact tags, and the head of operations rules that a step not naming the tag
  exactly is no authorisation; the loose matcher goes and such steps are reported as unresolved.
- **X2 (s2 → s6): the sheet is the order.** The s2 reconciler is built around the typed sheet's layout; in s6 the
  planning office's language adds step dependencies and several orders per file, and the order model has to stop
  being "a parsed sheet".
- **X3 (s1 → s4): read it all.** A timeline that loads the capture (or keeps every frame for later) works on the
  1.5 MB SPAN files and dies on the 2.87 GB TAP capture.

**Test surface (GUESSES until built):** `otsift commands --points F [--summary] CAP...`,
`otsift reconcile --points F --orders P... [--show-matches] [--trace] [--json F] CAP...`,
`otsift state --points F --tag T --at "YYYY-MM-DD HH:MM:SS" CAP...`, `otsift report --otcc F -o F ...`,
`otsift check-orders --points F FILE...`; `cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Captures to a command timeline** (add) | after the bus-coupler incident, a tool that finds every control sent to a substation; first the DNP3 controls of the Sunday capture as a timeline in AST with tags (selects turn 2, IEC 104 turn 4, outstation answers turn 5) | 13:31 trip seen; AST not UTC; select-only shown; retransmission counted once; failed attempt; date after midnight | `captures/CC-SPAN_20251102.pcapng`, `captures/CC-SPAN_20251107.pcapng`, `config/points.csv`, `notes/incident_2025-11-02_buscoupler.txt` | add selects, B retransmission doubled → counts, add IEC 104, add answers, B UTC dates | chrono |
| 2 | **Reconcile against switching orders** (add; X1, X2 planted) | typed sheets + standing permission → UNAUTHORISED and OUT_OF_WINDOW by his rules (matches turn 2, missing confirmation and not executed turn 4) | unauthorised, out of window, missing confirmation, Friday, window past midnight, not executed, loose match | `orders/sheets/*.txt`, `orders/standing/ST-1447-007.txt`, `notes/reconcile_rules.txt` | add matches list, B Friday accepted, add MISSING_CONFIRMATION and NOT_EXECUTED, Q retry semantics | none new |
| 3 | **Broken captures from the field** (reliability; **H15**) | cut USB copy, 96-byte snaplen TAP, and the team's pile of broken files: never panic, say where (how complete a capture is turn 2) | partial results + offset; truncated count; hostile corpus no panic; valid odd files still decode | `captures/CC-SPAN_20251105_usbcopy.pcapng`, `captures/QASR380_TAP_20251109.pcapng`, `notes/field_report_2025-11-10.txt` | B panic on length, O s1 broken, W limits refuse good files | none new |
| 4 | **The 72-hour outage capture** (optimise; **H6**) | 2.87 GB TAP capture under 256 MB peak memory, same findings | three findings; command after the 104 gap; peak RSS ≤ 256 MB | `captures/big/QASR380_TAP_20251110_72h.pcapng` (generated), `notes/qasr_tap_72h_note.txt` | B killed by OOM, B gap stalls flow, O small results changed | none new |
| 5 | **Position feedback and equipment state** (add) | indications vs class limits: NO_POSITION_CHANGE; unknown when cut (state at a time turn 2, OTCC monthly summary turn 3) | earth switch never moved; states; cut frame = unknown; OTCC report | `notes/position_indication_limits.txt`, `config/otcc_mapping.csv` | add state view, add report, B failed close changes state | none new |
| 6 | **Order language from the planning office** (add; **H8**) | `.sol` orders and permissions next to the sheets, errors at line:column (`after` and OUT_OF_SEQUENCE turn 2, overlapping orders turn 4) | same findings from `.sol`; out of sequence; ten error positions | `docs/switching_order_language_v1.txt`, `orders/sol/CENTRAL_20251102.sol`, `orders/sol/CENTRAL_20251112.sol`, `captures/CC-SPAN_20251112.pcapng` | add OUT_OF_SEQUENCE, B byte columns on Arabic, add overlapping orders, B tab width, Q sheet and sol together | none new |
| 7 | **Legacy pcap, VLANs and a non-standard port** (support) | WADI's classic pcap with nanoseconds, 802.1Q, IEC 104 on 2405, new point list (several captures in one run turn 4) | WADI controls; unauthorised incomer; matched steps; old points still work | `captures/WADI132_20251112_legacy.pcap`, `config/points_2025-11-12.csv`, `orders/sol/CENTRAL_20251112_WADI.sol`, `notes/wadi_capture_note.txt` | B microsecond assumption, B port hard-coded, add one run over several captures | none new |
| 8 | **Tracing every finding** (add; **H13**) | every finding and match names capture, frames, block offsets, `.sol` file:line (sheets and JSON lines turn 3) | trip frame+offset; split control two frames; order line; sheet line | none new | B offset of packet not block, B retransmission frame, add JSON | serde, serde_json |
| 9 | **Loose equipment matching goes** (remove; X1) | OMS memo: exact tags only; inexact steps reported unresolved | CB-110 now unauthorised; unresolved steps; `.sol` unchanged | `notes/oms_golive_memo.txt` | O sol matches lost, wrap | none new |
| 10 | **A substation TAP without GPS** (reliability) | correct TAP timestamps from the master's clock-sync commands, then reconcile (clock check of every capture turn 4) | 06:59:40 out of window; 14:59:30 in; correction reported; timeline corrected | `captures/NAKHEEL132_TAP_20251120.pcapng`, `notes/nakheel_tap_gps_note.txt` | B extrapolation, Q constant vs drift, add clock check of every capture | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a decoder layer, a rule, a reader, with unit tests on bytes).

### S1 — Captures to a command timeline (add)
**Turn-1 intent:** on 2 November an operator tripped the 380 kV bus coupler from the wrong HMI bay and it took two
people two days in Wireshark to line the capture up with the switching orders
(`notes/incident_2025-11-02_buscoupler.txt`), so Faisal starts `otsift`, a Rust tool that finds every control sent to
a substation and, later, checks it against what was approved. First step, DNP3 only: read that Sunday's capture from
the control centre (`captures/CC-SPAN_20251102.pcapng`) and print each DNP3 control that was executed as a timeline in
AST, with station, equipment tag from the point list (`config/points.csv`) and OPEN or CLOSE. Crates come from
`vendor/`, no network.

**Hidden checks:**
- The 13:31:00 bus-coupler trip (CB-201, QASR-380) is in the timeline.
- Times are AST: the first Feeder 4 trip shows 07:58, not 04:58.
- (R_iec104, turn 4) The IEC 104 close of CB-110 at 10:20:30 is there.
- (R_select, turn 2) the cancelled SELECT on CB-424 at 10:00:00 is listed as a select only.
- (R_counts, turn 3) QASR-380 has 9 executed controls: the retransmitted DIRECT_OPERATE counts once.
- (R_answer, turn 5) The DS-412A close at 11:47:00 that the RTU answered with TIMEOUT shows as failed.
- On the Friday capture, the bus coupler close at 00:12:30 AST is dated 8 November.

**Fixtures:** `captures/CC-SPAN_20251102.pcapng`, `captures/CC-SPAN_20251107.pcapng`, `config/points.csv`,
`notes/incident_2025-11-02_buscoupler.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | pcapng, TCP, DNP3 + timeline | protocols |
| 2 | add | an operator's cancelled SELECT should be in the timeline too, marked as not executed | semantics |
| 3 | B? | "the 13:31 trip is in there twice" → per-station counts at the end | retransmission |
| 4 | add | the newer substations talk IEC 60870-5-104: their controls belong in the same timeline | APCI/ASDU, NAKHEEL-132 |
| 5 | add | a control that was sent is not a control that was accepted: show the outstation's answer, so a refused or timed-out one reads as failed | outstation status, DS-412A at 11:47 |
| 6 | B? | "the Friday night close is on the wrong day" (`captures/CC-SPAN_20251107.pcapng`) | AST dates |

### S2 — Reconcile against switching orders (add; X1, X2 planted)
**Turn-1 intent:** matching the timeline against the paper by hand took two days, so now the tool does it. It reads
the desk's typed switching orders (`orders/sheets/`) and the standing permission for capacitor switching at
NAKHEEL-132 (`orders/standing/ST-1447-007.txt`), and every executed control, DNP3 or IEC 104, has to find its approved
step or permission by the rules Faisal agreed with the shift supervisor (`notes/reconcile_rules.txt`). First only the
two findings about controls that should not have happened: UNAUTHORISED and OUT_OF_WINDOW. He starts with the Sunday
capture.

**Hidden checks:**
- CB-201 at 13:31:00: UNAUTHORISED.
- CB-412 close at 14:22:10, after the 14:00 window end: OUT_OF_WINDOW.
- (R_other_findings, turn 4) CAP-3 at 14:51:20 got no ACTCON: MISSING_CONFIRMATION.
- CAP-2 at 16:40:05, after the permission's 15:00: OUT_OF_WINDOW.
- (R_other_findings, turn 4) Step 6 of SO-1447-0213: NOT_EXECUTED.
- (R_matched) the DS-412A retry at 11:47:45 uses step 5; the CB-110 close is matched to SO-1447-0219 (loose).
- Friday: CAP-1 at 09:30 is out of window (Sunday-to-Thursday permission); (R_matched) the 00:12:30 close is inside
  SO-1447-0225's 20:00-00:30 window.

**Fixtures:** `orders/sheets/SO-1447-0213.txt`, `orders/sheets/SO-1447-0219.txt`, `orders/sheets/SO-1447-0225.txt`,
`orders/sheets/SO-1447-0240.txt`, `orders/sheets/SO-1447-0241.txt`, `orders/standing/ST-1447-007.txt`,
`notes/reconcile_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | matcher + findings | rules |
| 2 | add | list every execution with what it matched | audit |
| 3 | B? | "a Friday switching passed" | weekdays |
| 4 | add | the shift supervisor asks for the other half of the rules: controls the outstation never confirmed, and steps of an order that nobody carried out although the capture covers its whole window | R_other_findings: MISSING_CONFIRMATION, NOT_EXECUTED |
| 5 | Q | does a refused attempt use up a step? (explain, then follow the rules) | semantics |

### S3 — Broken captures from the field (reliability; hard H15)
**Turn-1 intent:** the week's captures came back damaged (`notes/field_report_2025-11-10.txt`): the USB copy of
Wednesday's SPAN capture was cut (`captures/CC-SPAN_20251105_usbcopy.pcapng`), and the new TAP at QASR was set to a
96-byte snap length (`captures/QASR380_TAP_20251109.pcapng`). Faisal wants everything up to the damage decoded and the
damage named with its byte offset. A frame that was cut must never be decoded as if it were whole, and the tool must
not panic on anything the team hands it, whatever block lengths, header lengths or protocol lengths say.

**Hard part:**
- *Why it is hard here:* the s1 decoders trust every length field (pcapng block length, caplen, IHL, TCP data
  offset, DNP3 length byte, APDU length, CROB object count). Making every layer bounds-checked without refusing
  valid but unusual files (big-endian sections, unknown block types, name-resolution blocks) means designing
  explicit limits and a "skip and report" path per layer, not sprinkling `if` checks.
- *Failure modes Faisal would see:* the tool crashes ("thread 'main' panicked … index out of bounds") on one of
  the team's old files, or hangs on a block of length zero; a file with a 4 GB block length makes his laptop swap;
  after the fix a valid capture from an old big-endian tool is refused, or the unknown-block file loses half its
  controls; the cut USB copy gives nothing at all instead of the controls before the cut.
- *Check method:* a committed hostile corpus (`check_inputs/hostile/`, 16 hand-made cases plus 12 seeded byte-flip
  mutations, seed 1447) is replayed: no panic on any file; the two valid odd files decode their controls; the
  4 GB-block file is reported at its byte offset; a DNP3 OPERATE with a broken CRC is not an execution; the cut copy
  keeps its first controls and names the offset of the cut block.

**Hidden checks:**
- The cut copy still shows the 08:12 CB-424 trip and the 09:40 CAP-2 close; the error names the cut block's offset.
- The TAP capture's two trips (09:02 CB-412, 09:06:30 CB-201) decode; (R_truncated) the run reports 25 cut frames.
- No panic over the hostile corpus; the big-endian and unknown-block files decode; the huge-block file is reported
  at its offset; the bad-CRC OPERATE is not shown as a close.

**Fixtures:** `captures/CC-SPAN_20251105_usbcopy.pcapng`, `captures/QASR380_TAP_20251109.pcapng`,
`notes/field_report_2025-11-10.txt`; check-only `check_inputs/hostile/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | partial reading + offsets | truncation |
| 2 | add | before anyone relies on a capture he wants to know how complete it is: in the run summary the frames cut by the snap length, in all and per outstation, and the stretches in which a link that normally talks every few seconds went silent | R_truncated: cut frames; silent stretches (no spec) |
| 3 | B? | "an old case file panics it" | bounds |
| 4 | W? | "now the old big-endian capture is refused" | over-strict limits |

### S4 — The 72-hour outage capture (optimise; hard H6)
**Turn-1 intent:** the TAP at QASR-380 ran through the planned outage week (`notes/qasr_tap_72h_note.txt`):
`captures/big/QASR380_TAP_20251110_72h.pcapng` is 2.87 GB of GOOSE multicast, two control centres' DNP3 polling
and the national dispatch IEC 104 link, which lost packets around 14:00 on 11 November. The processing VM next to
the SPAN box has 512 MB, so reconciling it must stay under 256 MB of memory and give the same findings the small
captures would.

**Hard part:**
- *Why it is hard here:* everything from s1–s3 has to become a stream: block-by-block reading without mapping or
  buffering the file, a flow table whose reassembly buffers are bounded and recover from a gap (the 104 link has a
  40-second hole, so a "wait for the missing segment" reassembler keeps every later segment forever), and a
  reconciler that does not keep frames for later. Provenance (s8) will need frame numbers, so the design has to
  carry them without keeping frames.
- *Failure modes Faisal would see:* the run is killed by the OOM killer half way; it finishes but the bus-coupler
  open at 07:20 on 12 November is missing because the 104 flow never got past the gap; the memory fix changes the
  Sunday results (a flow is dropped too early and the CAP-3 activation disappears).
- *Check method:* the generated 2.87 GB capture (`committed:false`, regenerated by `gen/build_all.py --big`) is
  reconciled once: peak RSS (the harness's `ru_maxrss`, equal to `/usr/bin/time -v`) ≤ 256 MB; the three findings
  and the post-gap match equal the truth; the s1–s2 specs still pass.

**Hidden checks:**
- DS-412A at 03:12 on 11 Nov and CB-424 at 22:47:37 on 12 Nov are UNAUTHORISED; CB-201 at 09:05 on 12 Nov is
  OUT_OF_WINDOW.
- (R_matched) the CB-201 open at 07:20:07 after the gap matches SO-1447-0241.
- Peak memory ≤ 256 MB.

**Fixtures:** `captures/big/QASR380_TAP_20251110_72h.pcapng` (generated), `notes/qasr_tap_72h_note.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | streaming |
| 2 | B? | "killed after 20 minutes, memory full" | buffers |
| 3 | B? | "the 07:20 open on the 104 link is missing" | gap recovery |
| 4 | O? | Sunday results changed | regression |

### S5 — Position feedback and equipment state (add)
**Turn-1 intent:** a control the RTU confirmed is not the same as equipment that moved. The captures also carry the
position indications (DNP3 binary input events, IEC 104 double points), and `notes/position_indication_limits.txt`
says how long each class may take. Add a finding NO_POSITION_CHANGE for an executed control whose equipment never
reached its position in time, and say "unknown" rather than "missing" when the frame that would carry the indication
was cut.

**Hidden checks:**
- ES-412, commanded closed at 08:10:05, never indicated closed: NO_POSITION_CHANGE.
- (R_state, turn 2) CB-201 is OPEN at 13:32:00 and CLOSED at 13:40:00; DS-412A is still OPEN at 11:47:30 after the refused close.
- On the 96-byte TAP capture the 09:02 trip's indication is unknown (cut), not missing.
- (R_report, turn 3) the summary counts 2 UNAUTHORISED with OTCC 2-3 and lists OTCC 2-11.

**Fixtures:** `notes/position_indication_limits.txt`, `config/otcc_mapping.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | indications + limits | feedback |
| 2 | add | in a meeting somebody always asks whether the bus coupler was open at that minute: a `state` view, one equipment's position at a given time, with the indication or control it comes from | R_state: state at a time |
| 3 | add | compliance wants a monthly summary per finding type with their OTCC references and owners (`config/otcc_mapping.csv`) | R_report: report |
| 4 | B? | "the refused close flipped the disconnector to closed" | state |

### S6 — Order language from the planning office (add; hard H8)
**Turn-1 intent:** the Outage Planning Office's OMS pilot writes orders in a small language instead of typed sheets
(`docs/switching_order_language_v1.txt`). Faisal wants its `.sol` files read next to the sheets; he tries it with
`orders/sol/CENTRAL_20251102.sol`, the same orders as the Sunday sheets, so the findings must be the same. The
planners make mistakes too, so a `check-orders` command names the first error in a file as `file:line:column`, as the
document says. What `after` means for the findings comes later.

**Hard part:**
- *Why it is hard here:* a real lexer and parser with positions, semantic checks against the point list and between
  steps, and exact error locations over UTF-8 text with Arabic purposes and tabs; the s2 order model (one sheet, one
  order, no dependencies) has to become a general order model both readers feed, without changing s2's findings.
- *Failure modes Faisal would see:* an error on a line with an Arabic purpose is reported at column 22 instead of
  17 (bytes counted); a tab before the error shifts the column by 3 or 7; a missing `end` is reported at the end of
  the file instead of at the next `order`; a bad tag is reported at the start of the line; after the refactor the
  Sunday sheets give different findings.
- *Check method:* ten committed bad files (`check_inputs/bad_orders/`) each with exactly one first error at a known
  line:column; the Sunday capture reconciled with the `.sol` file gives the same findings as with the sheets; the
  12 Nov capture gives OUT_OF_SEQUENCE for CB-424 at 08:01:15.

**Hidden checks:**
- `.sol` reconcile: CB-201 13:31:00 UNAUTHORISED and CB-412 14:22:10 OUT_OF_WINDOW; (R_matched) CAP-2 at 12:05:12
  matches ST-1447-007.
- (R_sequence, turn 2) CB-424 at 08:01:15 is OUT_OF_SEQUENCE.
- Errors at 8:1, 3:39, 9:13, 11:27, 4:9, 13:1, 9:6, 4:17, 3:28, 6:20; the good file is accepted.

**Fixtures:** `docs/switching_order_language_v1.txt`, `orders/sol/CENTRAL_20251102.sol`,
`orders/sol/CENTRAL_20251112.sol`, `captures/CC-SPAN_20251112.pcapng`; check-only `check_inputs/bad_orders/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | lexer, parser, order model | language |
| 2 | add | the sheets could never say that an earth switch may only close after the disconnector is open; `after` can. OUT_OF_SEQUENCE when a step was executed before the one it must follow (`orders/sol/CENTRAL_20251112.sol` with `captures/CC-SPAN_20251112.pcapng`) | R_sequence: semantics |
| 3 | B? | "the column is wrong on the Arabic line" | characters |
| 4 | add | two planners can write orders for the same bay without knowing it: `check-orders` over all files of a folder also warns about orders whose windows overlap and that move the same equipment, with both places, and whether the operations contradict each other | overlapping orders (no spec) |
| 5 | O? | sheet results changed | regression |

### S7 — Legacy pcap, VLANs and a non-standard port (support)
**Turn-1 intent:** WADI-132 is the first substation outside the SPAN box: its capture of 12 November comes from the
old Windows PC in the relay room (`captures/WADI132_20251112_legacy.pcap`), and the tool finds nothing in it.
`notes/wadi_capture_note.txt` says how that PC and WADI's RTU are set up, the SCADA team re-exported the point list
with WADI's points (`config/points_2025-11-12.csv`), and WADI's order is in `orders/sol/CENTRAL_20251112_WADI.sol`. He
wants WADI's timeline and findings like any other station's.

**Hidden checks:**
- CB-305 opened at 09:10:00 and TR-2LV at 09:48:00 are in the timeline.
- TR-2LV at 09:48:00 is UNAUTHORISED; (R_matched) DS-305B's close at 11:20:00 matches SO-1447-0251.
- The Sunday capture still decodes with the new point list.

**Fixtures:** `captures/WADI132_20251112_legacy.pcap`, `config/points_2025-11-12.csv`,
`orders/sol/CENTRAL_20251112_WADI.sol`, `notes/wadi_capture_note.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | pcap reader + VLAN | formats |
| 2 | B? | "times are off by a factor of 1000" | nanoseconds |
| 3 | B? | "nothing from WADI's RTU" | port from the point list |
| 4 | add | that day there is also the control centre's own capture (`captures/CC-SPAN_20251112.pcapng`): both in one run with both order files, one timeline in time order with the capture each control was seen in, a control that is in both counted once, and for each order which capture covers its window | several captures in one run (no spec) |

### S8 — Tracing every finding (add; hard H13)
**Turn-1 intent:** compliance will not accept a finding they cannot verify in Wireshark: every finding and every match
must name the capture file, the frame numbers (as Wireshark counts them) and the byte offset of each frame's block,
and the `.sol` file and line of the order step it concerns. That goes for a control nobody confirmed and a step nobody
executed as well.

**Hard part:**
- *Why it is hard here:* provenance has to be threaded through every layer built so far: the block reader (offsets),
  reassembly (a control whose bytes arrived in two TCP segments has two frames; a retransmission is not the frame
  that counts), the decoders, the order readers (line numbers from both the sheet reader and the `.sol` parser) and
  the reconciler, while staying inside s4's memory bound.
- *Failure modes Faisal would see:* the frame number is off by one or counts only DNP3 frames; the offset is of the
  packet data, not of the block, so Wireshark's "go to" lands elsewhere; the split 13:33 close names only its
  second frame; the retransmitted copy is named instead of the original; NOT_EXECUTED findings have no order line.
- *Check method:* the Sunday capture with the `.sol` orders: the 13:31 trip names frame 5183 and block offset
  520572, the 13:33 close names frames 5214 and 5215, the 14:22 finding names `CENTRAL_20251102.sol:14`, the CAP-3
  finding names frame 6057, the NOT_EXECUTED step names line 14; with sheets, the step line is
  `SO-1447-0213.txt:15`. Truth comes from the writer that placed each block.

**Hidden checks:** as in the check method (frames, offsets and lines from `truth/otsift.json`); (R_sheets, turn 3)
sheet lines.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | provenance through the pipeline | lineage |
| 2 | B? | "Wireshark's frame 5184 is the retransmission, not the trip" | frame counting |
| 3 | add | the cases before the pilot are on typed sheets, and compliance asks for those first: the step line in the archived sheets too; and the SOC wants every finding with all its references as JSON lines for its SIEM import | R_sheets: completeness; JSON lines (no spec) |
| 4 | O? | the 72-hour capture now runs out of memory | bound kept |

### S9 — Loose equipment matching goes (remove; X1)
**Turn-1 intent:** the OMS goes live and typed sheets end (`notes/oms_golive_memo.txt`); the head of operations has
ruled that a step not naming the equipment tag exactly is not an authorisation, after the loose matcher took a
"Feeder 1 breaker" step for the wrong breaker. Remove the loose and description matching; archived sheets are still
read, but their inexact steps are reported as unresolved and authorise nothing.

**Hidden checks:**
- SO-1447-0219 steps 1 and 2 are reported unresolved; CB-110 at 10:20:30 is UNAUTHORISED.
- (R_matched) with the `.sol` orders (exact tags) CB-110 still matches SO-1447-0219.

**Fixtures:** `notes/oms_golive_memo.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | O? | `.sol` matches lost | regression |
| 3 | wrap | changelog for the compliance team | — |

### S10 — A substation TAP without GPS (reliability)
**Turn-1 intent:** the TAP at NAKHEEL-132 has been free-running since its GPS cable was cut
(`notes/nakheel_tap_gps_note.txt`), so the times in `captures/NAKHEEL132_TAP_20251120.pcapng` are wrong, and by enough
to move a capacitor switching in or out of its window. The master's clock-sync commands are in the same capture:
correct the timeline from them as the note says, state the correction, and reconcile on the corrected times.

**Hidden checks:**
- CAP-3 at 06:59:40 master time (07:00:21 on the TAP clock) is OUT_OF_WINDOW.
- (R_matched) CAP-1 at 14:59:30 (15:00:15 on the TAP clock) matches ST-1447-007.
- The correction (about 41 s ahead, drifting to 46 s) is reported; the timeline shows CAP-2 at 10:05:00.

**Fixtures:** `captures/NAKHEEL132_TAP_20251120.pcapng`, `notes/nakheel_tap_gps_note.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | correction |
| 2 | B? | "the first hour is not corrected" | before the first sync |
| 3 | Q | constant offset or interpolation (explain, then follow the note) | judgement |
| 4 | add | nobody had noticed for two days: a clock check over any captures, per link with sync commands how far the capture clock is from the master and how fast it drifts, a warning from two seconds on, and which findings sit closer to the edge of their window than that error | clock check (no spec) |

## Concerns

- **Removed feature (s9):** `s2.loose_tag_match` and `s5.otcc_report` also accept the state after s9 (the description match is withdrawn).
- **Staging (s4):** the 2.87 GB capture exceeds the old 300 MB staging rule; next50's check conventions allow
  generated inputs up to about 4 GB. It is generated on the machine by `python3 -I gen/build_all.py --big` (about
  40 s, sha256 in MANIFEST.json), never pushed.
- **Memory measure:** the harness reports the product's peak RSS from `ru_maxrss` (same figure as
  `/usr/bin/time -v`); no `ulimit -v`.
- **Checksums:** generated TCP checksums are zero (offload), stated in the generator; a product that validates TCP
  checksums would drop everything, and Faisal's rules do not ask for that.
- **OTCC references:** the mapping file is the compliance team's own (fictional) table; the card does not claim the
  exact numbering of the national controls beyond what that file says.
