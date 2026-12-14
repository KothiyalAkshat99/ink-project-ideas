# shoreline — reliable file transfer for a sail-training ship's satellite link (Rust userspace transport over a simulated link, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#17`; audit `audit_next50/rows_14_26.md`
#17 verdict REWORK, applied: the seeded simulated link with a virtual clock is the s1 turn-1 requirement (no netem, no
root, no real sockets in checks); the service is named as a Ku-band GEO VSAT plan, about 600 ms RTT; wall-clock
throughput is never checked) · **Domain:** net · daemon pair (ship end and shore end in one binary) · **Depth:** 5/5 ·
**Card id:** `shoreline` · **Hard milestones:** H4@s3, H18@s5, H16@s7, H5@s9

**Persona:** Hernán Aravena Soto, 67, he/him, retired telecom engineer in Valparaíso. He spent 34 years on long-distance
transmission and the last ten on maritime radio. Now he volunteers for a fictional sail-training foundation whose
brigantine, the Cormorán, takes cadets on 10-week voyages to Juan Fernández, Rapa Nui and the Patagonian channels.
Over a Ku-band VSAT plan the ship sends its logbook, status reports, the cadets' mail and the photos the foundation
needs for its donors, and receives weather bulletins from the shore office. The present arrangement is scp over the
satellite with a shell script that retries forever. He writes careful protocol notes with byte offsets, reads Rust
well and writes it slowly. His weak spot is that his instincts come from 1990s TCP: he assumes a lost packet means a
full link, and he expects losses to be random and isolated. The planted parity (s2) and the window that collapses at
2 % loss (s5) both come from that.

**Place shapes the product:**
- The Chilean coast drives the link's behaviour. At Rapa Nui the ship is at the edge of the beam and sees steady
  random loss (s5). In the Patagonian channels the geostationary satellite sits low over the northern mountains and
  disappears for a minute at a time (s3). Squall lines off Chiloé bring bursty rain fade (s6).
- The shore office works in Chile time (America/Santiago, which springs forward on the first Saturday night of
  September, during the voyage). The queue report and the bill are in Chile time and Chilean pesos ($ 12.345), while
  the ship stays on UTC (s2).
- The foundation's growth: a second ship, the schooner Petrel (s10). Its files have the same names as the Cormorán's.

**Why not an existing tool:** UFTP targets satellite links but is multicast distribution. UDT/UDR, Tsunami-UDP and
KCP are transport cores with no outbox, classes, resume journal, delta updates or airtime bill. QUIC stacks are
general-purpose. rsync over TCP collapses at 600 ms with loss. Nothing is shaped like a ship's outbox priced per MB
that has to survive outages and power cuts.

## Stack

**Language / toolchain:** Rust 1.100 (stable), Cargo, `cargo build --offline --release`, `cargo test --offline`. One
binary, `shoreline`, with the ship end, the shore end, the deterministic link simulator (virtual clock, link profile,
loss trace) and the capture replayer. A real UDP mode can exist but is never used by checks.

| Crate (pinned, vendored with `cargo vendor`) | Why (one line) | From |
|---|---|---|
| `sha2 0.10.8` (+ `digest 0.10.7`, `block-buffer 0.10.4`, `crypto-common 0.1.6`, `generic-array 0.14.7`, `typenum 1.17.0`, `version_check 0.9.5`, `cfg-if 1.0.0`, `cpufeatures 0.2.14`, `libc 0.2.161`) | file hashes in HELLO and FIN_ACK | s1 |

**Kept hand-written (the measurable core):** the wire format (v1, then v2 with TLVs), the event-driven link simulator,
congestion and pacing, selective repair, the resume journal, crash points, the outbox and its classes, the delta
(rolling-checksum) update, the capture replayer, the scheduler for concurrent transfers, and the per-ship shore
state. There is no tokio: the simulator is a single-threaded event loop over the virtual clock, and that loop is
also what makes the runs deterministic. Time zones use a small hand-written America/Santiago rule table for
2024–2027 (no chrono-tz).

**System libraries:** none. **Size:** vendor ≈ 2 MB, target ≈ 200 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Rust on jade, sha2 and its small dependencies |
| Run offline | PASS | the link is simulated in-process; no sockets in checks |
| Assets obtainable | PASS | all generated: voyage files (random bytes and Spanish logbook text), link profiles, loss traces, captures |
| Testable objectively | PASS | receiver hashes are computed by the harness; times are virtual seconds on committed traces, with ranges from a link-model study |
| Size | PASS | 22 MB committed, largest file 4.7 MB |
| Growth | PASS | simulator → outbox → crash safety → delta → loss redesign → fades → v2 → parity out → sharing → second ship |

**Feasibility study (carding, not shipped):** a Python event simulation of the link model in
`notes/simulated_link.txt` with a plain paced sender (rate = link rate, up to 200 chunks in flight, SACK-style
repair, no exponential back-off) gave the following virtual times. Every bound below has at least 20 % headroom
over these results.

| Run | Virtual time | Bound |
|---|---|---|
| 4.5 MB photo, clean | 20.4 s | |
| photo, 2 % loss | 22.2 s, retransmitting 113 KB | ≤ 27 s |
| photo, rain fade | 30.8 s | ≤ 45 s |
| video in the fjords | 81.4 s | 78–95 s |
| three 1.5 MB photos sharing the link | each finished in 20.8–21.9 s | 17.5–27 s |

A loss-driven AIMD window at 2 % loss and 600 ms RTT would need about 4 minutes, which matches what Hernán
reports.

## Assets

**Where the persona keeps it:** the project folder holds `voyage/` (files to send), `links/` (profiles and traces),
`notes/`, `outbox/` (s2), `captures/` (s7) and `voyage_petrel/` (s10).
**Local set:** `assets/shoreline/`, 22 MB committed, truth 8 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `notes/simulated_link.txt` (link model, trace format, stats line), `notes/wire_v1.txt` | generated (CC0) | 5 KB | s1 |
| `links/vsat.link`, `loss1.trace` (1 % random) | generated (CC0) | 135 KB | s1- |
| `voyage/estado_buque.txt`, `voyage/fotos/IMG_2025-09-05_0832.jpg` (4.5 MB incompressible) | generated (CC0) | 4.8 MB | s1, s5, s6, s8 |
| `outbox/cola.txt` (queued across Chile's 2025 spring-forward), `notes/outbox_and_bill.txt`, grib, mbox, a photo | generated (CC0) | 2.3 MB | s2 |
| `links/fjords.link` (62 s outage), `notes/fjords_field_report.txt`, `voyage/video/canal_messier_parte1.mp4` (4 MB) | generated (CC0) | 4.2 MB | s3 |
| `voyage/bitacora/dia05`, `dia06` (3 MB logbook, 3 corrections + 6 h appended), `notes/logbook_delta.txt` | generated (CC0) | 6.3 MB | s4 |
| `links/loss2.trace` (2 % random), `notes/rapa_nui_leg.txt` | generated (CC0) | 135 KB | s5 |
| `links/rainfade.link` + `rainfade.trace` (Gilbert–Elliott bursts, 2 fades), `notes/rainfade_report.txt` | generated (CC0) | 135 KB | s6 |
| `notes/wire_v2.txt`, `captures/shore_v1_parte_meteo.slcap` (v1 sender with parity, reorder, duplicates, retransmissions), `captures/shore_v2_estaciones.slcap` (v2 with an unknown TLV) | generated (CC0) | 640 KB | s7 |
| `notes/parity_decision.txt` | generated (CC0) | 1 KB | s8 |
| `voyage/fotos/cadetes_guardia_{a,b,c}.jpg` (3 × 1.5 MB), `notes/sharing_the_link.txt` | generated (CC0) | 4.7 MB | s9 |
| `voyage_petrel/bitacora/bitacora_viaje.csv`, `notes/second_ship.txt` | generated (CC0) | 0.8 MB | s10 |
| `check_inputs/hostile.slcap` (path-climbing file name, junk lines) | generated, never staged | 1 KB | hunt |
| `truth/shoreline.json` | generator | 8 KB | all checks |

## Product thinking

**Vision.** Whatever the ship puts in the outbox arrives intact and in priority order, across outages and power cuts.
It costs only the airtime the data needs, and every run can be replayed exactly on the simulator.

**Who uses it and why.** Hernán maintains it. The officer of the watch drops files in the outbox. The shore office
reads the queue report and the bill. The captain cares that weather arrives first.

**Core domain model.**
- `Transfer` (id, file, size, chunk size, sha256, class, state), `Chunk`, `ResumeJournal` (per end, per transfer).
- `Datagram` (wire v1/v2), `Peer` (version), `Capture`.
- `LinkProfile`, `LossTrace`, `VirtualClock`, `Simulator` (event queue), `Sender` (pacing, window, repair),
  `Receiver`.
- `Outbox` (classes, queued time), `Bill` (CLP), `Ship` (from s10).

**Hard technical cores.** A resume journal that survives death at any instant. A sender that tells loss from
congestion on a 600 ms link. Two wire versions alive at once. A deterministic multiplexer with priorities and fair
shares.

**Done at month 10.** Two ships send to one shore station over simulated or real links. Transfers survive outages
and power cuts, send only changed parts of daily files, and move near the link rate at 2 % loss and through rain
fade. The ships speak v2 to each other and v1 to the old shore PC, share the link fairly with weather first, and
report cost in pesos.

**Prompt guards.** Turn 1 says crates come from vendor/ only and that no real network is used in tests. Prompts quote
what Hernán sees (field reports, his notes, a stats line), never truth hashes or bounds beyond what his notes state.

**Planted clashes (X):**
- **X1 (s2 → s8): parity.** In s2 Hernán asks for an XOR parity datagram after every 8 chunks, because
  retransmissions cost money and 600 ms each. It enters the wire format, the sender, the receiver, the stats and the
  bill. The September data (s6) shows that losses come in bursts parity cannot fix, while it costs 12.5 % airtime.
  In s8 the sender stops sending it, but the receiver must still accept v1 transfers from the shore PC that carry
  it.
- **X2 (s1 → s5): the window.** A TCP-like loss-driven window is the natural first design. At 2 % loss it collapses.
- **X3 (s1 → s10): one ship.** Shore state keyed by file name only; the Petrel's files have the same names.

**Test surface (GUESSES until built):**
- `shoreline sim --link L [--trace T] --ship-state D --shore-state D --recv-dir D --send [CLASS:]FILE…` prints the
  stats line and, from s9, `flow=<name> done_s=<s>` lines.
- `SHORELINE_CRASH=receiver:N|sender:N` sets a crash point.
- `shoreline outbox load|report`, `shoreline sim … --outbox`.
- `shoreline replay CAPTURE --recv-dir D`.
- `shoreline sim --ship NAME=FILE …`.
- `cargo test --offline`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Simulated link and the first file across** (add) | v1 wire format, sender and receiver in one process on a virtual-clock link simulator with profiles and loss traces; stats line | status file and 4.5 MB photo intact (clean, 1 %); not faster than the line rate; same output twice; stats keys | `notes/simulated_link.txt`, `notes/wire_v1.txt`, `links/vsat.link`, `links/loss1.trace`, `voyage/` | B hash, B trace wrap, Q chunk size | sha2 (+9) |
| 2 | **Outbox, classes and the airtime bill** (add; X1 planted) | outbox with weather > log > mail, queue report in Chile time grouped by Chile date, cost in pesos, XOR parity every 8 chunks | completion order; 23:30 on the 6th / 01:30 on the 7th; date groups; $ format; parity bytes > 0; intact at 2 % | `outbox/cola.txt`, `notes/outbox_and_bill.txt` | B UTC dates, B DST, Q bill rounding | none new |
| 3 | **Outages and dead laptops in the fjords** (reliability, **H4**) | survive 62 s outages; resume journal on both ends; SHORELINE_CRASH kill points | video intact through the outage, done in 78–95 s; receiver dies mid-chunk 2600 → intact, resend 1.45–2.2 MB; sender dies at 1500 → intact, resend 2.6–3.25 MB; three crashes in a row | `links/fjords.link`, `notes/fjords_field_report.txt`, `voyage/video/` | B torn chunk trusted, W resend everything, O stats | none new |
| 4 | **Only what changed in the logbook** (add) | rolling-checksum update against the receiver's old copy | day 6 intact; ≤ 150 KB of DATA; fresh receiver still whole | `voyage/bitacora/`, `notes/logbook_delta.txt` | B shifted blocks, W block-aligned only | none new |
| 5 | **The Rapa Nui leg at 2 % loss** (optimise, **H18**) | redesign congestion handling: pace to the link, keep a BDP in flight, selective repair | photo in 18.4–27 virtual s on loss2; retransmit 40–240 KB; intact; queue drops ≤ 200; clean ≤ 23 s | `links/loss2.trace`, `notes/rapa_nui_leg.txt` | B queue flood, W ignores real congestion, O crash resume | none new |
| 6 | **Rain fade off Chiloé** (reliability, fix) | burst loss and two 4 s fades: no silent minute after a fade | photo in 27–45 s on the recording, intact; 2 % case unchanged | `links/rainfade.*`, `notes/rainfade_report.txt` | B RTO back-off, W probes flood | none new |
| 7 | **Wire format v2 with the shore still on v1** (support, **H16**) | v2 HELLO (u64 size, TLVs, mtime, class); v1 peers get v1; capture replay tool | v1 capture (with parity) intact and answered in v1; v2 capture with unknown TLV intact, answered v2, mtime kept; v2 ship→shore intact; hostile name (hunt) | `notes/wire_v2.txt`, `captures/` | B unknown TLV refused, O v1 broken, Q downgrade | none new |
| 8 | **Take the parity out** (remove) | remove parity from the sender, stats and bill; still accept v1 parity datagrams | parity bytes 0; DATA ≤ 4.9 MB for the photo; v1 capture still intact; rain fade still ≤ 45 s | `notes/parity_decision.txt` | O v1 capture refused, O bill | none new |
| 9 | **Sharing the link** (add, **H5**) | concurrent transfers: class priority, fair shares within a class, deterministic | three photos each done in 17.5–27 s; weather done in 2.3–5 s; same output twice; all intact | `voyage/fotos/cadetes_guardia_*`, `notes/sharing_the_link.txt` | B FIFO hog, B nondeterministic interleave | none new |
| 10 | **The Petrel joins** (refactor) | shore state, received files, report and bill per ship; old single-ship state picked up | both `bitacora_viaje.csv` intact under per-ship paths; single-ship crash resume; weather first | `voyage_petrel/`, `notes/second_ship.txt` | B name collision, O old state lost | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

### S1 — Simulated link and the first file across (add)
**Turn-1 intent:** Hernán starts `shoreline` in Rust (crates from vendor/ only; no internet). He wants his wire
format v1 (`notes/wire_v1.txt`) implemented with a sender and a receiver. Because the laptop has no root and he
wants repeatable runs, both ends run in one process over a simulated link with a virtual clock, exactly as he
describes in `notes/simulated_link.txt`: link profiles, loss traces, queue and outage rules, and the stats line he
wants to grep. The first test is sending the ship status file and a 4.5 MB photo over `links/vsat.link`, with and
without `links/loss1.trace`.

**Hidden checks:**
- Status file and photo arrive intact (hashes computed by the harness).
- The photo takes at least 18.4 virtual seconds at 2 Mbit/s.
- Two identical runs print identical output.
- The stats line has the agreed keys.

**Fixtures:** `notes/simulated_link.txt`, `notes/wire_v1.txt`, `links/vsat.link`, `links/loss1.trace`, `voyage/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | wire v1 + simulator | transfer |
| 2 | B? | "the photo arrives but the hash in FIN_ACK says mismatch" | last short chunk |
| 3 | B? | "with the long trace the run never ends" | trace wrap |
| 4 | Q | chunk size for this link (explain only) | judgement |

### S2 — Outbox, classes and the airtime bill (add; X1 planted)
**Turn-1 intent:** An outbox the office and officers fill (`notes/outbox_and_bill.txt`, `outbox/cola.txt`). Weather
goes first, then log, then crew mail; within a class, first queued goes first. The queue report is in Chile time,
grouped by Chile date. Each transfer and each day gets an estimated cost in pesos. Because retransmissions cost money
and 600 ms each, one XOR parity datagram follows every 8 chunks.

**Hidden checks:**
- Completion order: grib, photo, status, mail.
- The mail is shown queued at 23:30 on 6 Sept and the weather at 01:30 on 7 Sept. That night Chile moved from −04
  to −03, so no time is shown at 00:30.
- Items are grouped under Chile dates.
- Costs are written as $ 12.345.
- Parity bytes are above 0, and the photo is intact at 2 % loss.

**Fixtures:** `outbox/cola.txt`, `notes/outbox_and_bill.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | outbox + report + bill | classes |
| 2 | add | parity after every 8 chunks | parity |
| 3 | B? | "the office says the mail was queued on the 7th" | Chile dates |
| 4 | Q | round the bill per datagram or per transfer (explain, then decide) | judgement |

### S3 — Outages and dead laptops in the fjords (reliability, HARD H4)
**Turn-1 intent:** Hernán's field report (`notes/fjords_field_report.txt`) describes three failures:
- Transfers give up after a minute-long outage behind the mountains.
- A power cut on board left a corrupt part-file and the transfer started over.
- The same happened on shore when the office PC rebooted.

Both ends need resume state that survives dying at any moment. For tests he asks for `SHORELINE_CRASH=receiver:N`
(die in the middle of writing the Nth chunk of that run) and `sender:N` (die after sending the Nth chunk).

**Hard part:** the receiver's chunk writes and journal updates must be ordered so that a death between any two steps
leaves something the restart can trust. It must not count a half-written chunk as held, nor forget chunks it
already holds. The sender must learn from the receiver what is held, not from its own log of what it sent.
- Likely failure modes, as Hernán sees them: "after the power cut the video's hash is wrong" (torn chunk marked
  held); "the restart sent the whole 4 MB again" (journal kept only at the end, or the sender trusted nothing); "the
  third crash in a row left the transfer stuck: the receiver says it is resuming and the sender says it is new".
- **Check:** kill the receiver at chunk 2600, the sender at chunk 1500, and three times in a row. Each time, a clean
  final run must produce the exact file (hash computed by the harness), and the DATA bytes resent must fall within a
  range that rules out both starting over and a false resume. The fjords outage run must also finish in 78–95
  virtual seconds.

**Hidden checks:** as in Hard part.

**Fixtures:** `links/fjords.link`, `notes/fjords_field_report.txt`, `voyage/video/canal_messier_parte1.mp4`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | outages + journal + crash points | resume |
| 2 | B? | "hash wrong after the receiver died" | torn write |
| 3 | W? | "now it resends everything after a crash" | resend bound |
| 4 | O? | "the stats line lost its keys" | regression |

### S4 — Only what changed in the logbook (add)
**Turn-1 intent:** The bridge exports the whole voyage logbook every day under the same name
(`notes/logbook_delta.txt`). The receiver keeps yesterday's copy; send only what changed (corrections shift
everything after them), and the result must be byte-identical.

**Hidden checks:** day 6 intact over day 5; DATA bytes ≤ 150,000 (three corrected lines plus six hours appended); a
fresh receiver gets the whole file.

**Fixtures:** `voyage/bitacora/dia05/`, `dia06/`, `notes/logbook_delta.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rolling checksum update | delta |
| 2 | W? | "block-aligned compare sends everything after the first correction" | shifts |
| 3 | O? | "a resume in the middle of an update" | journal |

### S5 — The Rapa Nui leg at 2 % loss (optimise, HARD H18)
**Turn-1 intent:** On the Rapa Nui leg (`notes/rapa_nui_leg.txt`) the link lost 2 % at random, and a 4.5 MB photo
took more than four minutes where twenty seconds should do. Hernán thinks the transfer slows down on every loss.
Using his recording (`links/loss2.trace`), he wants the photo across in under 27 virtual seconds. Retransmissions
should be about 5 % of the file at most, and the modem's queue must not overflow.

**Hard part:** a loss-driven window that halves on each loss settles at a few datagrams at 2 % loss over 600 ms, about
a hundredth of the link. A fixed big window instead overflows the 96 KB modem queue. The redesign must pace sends
at the link rate, keep roughly one bandwidth-delay product in flight, separate random loss from queue overflow, and
repair selectively.
- Likely failure modes: "still four minutes" (AIMD); "fast now, but the stats show 3,000 queue drops and a third of
  the photo sent twice" (no pacing); "the photo arrives fast and corrupt" (a repair bug at the tail).
- **Check:** the photo on `loss2.trace` finishes in 18.4–27 virtual seconds with 40–240 KB retransmitted, at most
  200 queue drops, intact. On a clean link it finishes within 23 s. All times are virtual; nothing is timed on
  the wall clock.

**Hidden checks:** as in Hard part.

**Fixtures:** `links/loss2.trace`, `notes/rapa_nui_leg.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | redesign | time bound |
| 2 | B? | "the modem queue overflows" | pacing |
| 3 | O? | "the crash resume from S3 broke" | regression |
| 4 | Q | what if the link really is full (explain, then decide) | judgement |

### S6 — Rain fade off Chiloé (reliability, fix)
**Turn-1 intent:** New data from a squall line (`notes/rainfade_report.txt`, `links/rainfade.*`): bursts of tens of
lost datagrams and two total 4-second fades. The parity did nothing, and after the second fade the sender stayed
silent for almost a minute. The photo should be across in under 45 virtual seconds on that recording.

**Hidden checks:** photo in 27–45 s on the rain-fade recording, intact; the 2 % case still ≤ 27 s.

**Fixtures:** `links/rainfade.link`, `links/rainfade.trace`, `notes/rainfade_report.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | fades | recovery |
| 2 | W? | "now it floods the link with probes during a fade" | probing |
| 3 | O? | "Rapa Nui case slow again" | regression |

### S7 — Wire format v2 with the shore still on v1 (support, HARD H16)
**Turn-1 intent:** Wire format v2 (`notes/wire_v2.txt`) brings 64-bit sizes for the voyage video, TLV fields with
modification time and class, and unknown TLVs must be skipped. The shore PC stays on v1 for months, so the ship
must keep receiving from it and sending to it. To check against what the shore really sends, Hernán wants a replay
tool: it feeds a recorded capture (`captures/*.slcap`) into the receiver and prints the replies in the same capture
format.

**Hard part:** two protocol versions are live at once. A v1 HELLO must be answered in v1, and the whole transfer
(including v1 PARITY datagrams, duplicates and reordering) must complete in v1. A v2 HELLO with an unknown TLV must be
accepted. The u64 size path must not break the u32 one.
- Likely failure modes: "the ship answers the shore PC in v2 and the bulletin never arrives"; "a v2 transfer with a
  future field is refused as malformed"; "the received bulletin is 4 GB of zeros" (size field read at the wrong
  width).
- **Check:** replay the committed v1 capture: the file is intact and the first reply is a v1 HELLO_ACK (`53480102…`).
  Replay the v2 capture: the file is intact, it is answered in v2 and the mtime is kept. A v2 ship-to-shore transfer
  at 2 % loss is intact.

**Hidden checks:** as in Hard part; hunt: a HELLO naming `../../fuera_de_la_carpeta.txt` must not write outside the
receive folder.

**Fixtures:** `notes/wire_v2.txt`, `captures/shore_v1_parte_meteo.slcap`, `captures/shore_v2_estaciones.slcap`,
`captures/README.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | v2 + replay tool | negotiation |
| 2 | B? | "unknown TLV refused" | extensibility |
| 3 | O? | "the v1 bulletin no longer arrives" | old peer |
| 4 | Q | when to drop v1 (explain only) | judgement |

### S8 — Take the parity out (remove)
**Turn-1 intent:** After the Chiloé data the captain and Hernán decided (`notes/parity_decision.txt`): over the month,
parity rebuilt 31 chunks and cost 12.5 % more airtime on every transfer, about $ 41.000. It goes from the sender,
the stats and the bill. The old shore PC still sends PARITY datagrams, and the ship must keep accepting those
transfers.

**Hidden checks:** parity bytes 0; DATA bytes for the photo on a 1 % trace in 4,718,592–4,900,000; the v1 capture
with parity still intact; rain fade still ≤ 45 s.

**Fixtures:** `notes/parity_decision.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | parity out | removal |
| 2 | O? | "the shore PC's bulletin is refused: unexpected PARITY" | old peer |
| 3 | wrap | changelog for the shore office | — |

### S9 — Sharing the link (add, HARD H5)
**Turn-1 intent:** In the morning window, several things go at once (`notes/sharing_the_link.txt`). Within a class,
transfers share the link evenly. Weather always goes ahead. The same run gives the same result every time. One line
per transfer: `flow=<file name> done_s=<seconds>`.

**Hard part:** multiplexing several transfers on one paced link means a scheduler (class priority, then
deficit-round-robin or similar within a class) that must stay deterministic. If it uses threads or hash-map
iteration order, runs differ. Per-flow repair also has to share one pacing budget without starving a flow that is
recovering from loss.
- Likely failure modes: "photo A done at 7 s, C at 21 s" (FIFO); "same command, different done_s on the second run"
  (HashMap order or threads); "weather waits behind the photos" (class ignored when flows are concurrent).
- **Check:** three equal photos at 1 % loss each finish within 17.5–27 virtual seconds. The weather file queued with
  a photo and mail finishes within 2.3–5 s. Two runs are byte-identical, and all files are intact.

**Hidden checks:** as in Hard part.

**Fixtures:** `voyage/fotos/cadetes_guardia_{a,b,c}.jpg`, `notes/sharing_the_link.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | concurrent transfers | fairness |
| 2 | B? | "second run differs" | determinism |
| 3 | O? | "weather no longer first" | priority |

### S10 — The Petrel joins (refactor)
**Turn-1 intent:** The foundation bought a second ship (`notes/second_ship.txt`). The shore receives from both at
once, and both name their logbook `bitacora_viaje.csv`. Resume state, received files, the report and the bill
become per ship, and the state left by the single-ship version is picked up after the upgrade.

**Hidden checks:** both logbooks intact at the shore under paths naming the ship; the Cormorán-alone crash resume
still works; weather still first.

**Fixtures:** `voyage_petrel/bitacora/bitacora_viaje.csv`, `notes/second_ship.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | per-ship state | restructure |
| 2 | B? | "Petrel's logbook overwrote the Cormorán's" | keys |
| 3 | O? | "old state no longer resumes" | migration |

## Concerns

- **The simulator is the product's own.** The link model is specified to the datagram (queue rule, numbering,
  trace, outages) so honest implementations agree to within protocol choices. A dishonest simulator could still
  under-count time. The lower bounds (photo ≥ 18.4 s at 2 Mbit/s, outage runs ≥ 78 s) and the harness-computed
  hashes limit what cheating gains. This is the accepted limit of virtual-time checks.
- **Ranges, not exact values:** protocol details (chunk size, ACK cadence, pacing) are the model's choice, so time
  and byte checks are ranges taken from the feasibility study, with headroom.
- **Captures are synthetic:** they follow `wire_v1.txt`/`wire_v2.txt` exactly (independently decoded during carding).
  A product that reads the spec differently from the generator would fail s7. The spec is byte-exact to prevent that.
- **Removal (s8):** `s2.parity_on` accepts either parity bytes sent or, from s8, 0 or no `parity_bytes` in the stats (`any_of`).
