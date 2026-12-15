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
| 1 | **Simulated link and the first file across** (add) | v1 sender and receiver in one process on a virtual-clock link; the status file across a clean link; loss traces with resends and the stats line follow in later turns | status file and 4.5 MB photo intact (clean, 1 %); not faster than the line rate; same output twice; stats keys | `notes/simulated_link.txt`, `notes/wire_v1.txt`, `links/vsat.link`, `links/loss1.trace`, `voyage/` | B hash, B trace wrap, Q chunk size | sha2 (+9) |
| 2 | **Outbox, classes and the airtime bill** (add; X1 planted) | an outbox sent in class order (weather > log > mail, then queue order); later turns: the queue report in Chile time, the cost in pesos, XOR parity every 8 chunks | completion order; 23:30 on the 6th / 01:30 on the 7th; date groups; $ format; parity bytes > 0; intact at 2 % | `outbox/cola.txt`, `notes/outbox_and_bill.txt` | B UTC dates, B DST, Q bill rounding | none new |
| 3 | **Outages and dead laptops in the fjords** (reliability, **H4**) | resume state on both ends that survives dying at any moment, with the SHORELINE_CRASH kill points; later turns: minute-long outages, list of half-done transfers | video intact through the outage, done in 78–95 s; receiver dies mid-chunk 2600 → intact, resend 1.45–2.2 MB; sender dies at 1500 → intact, resend 2.6–3.25 MB; three crashes in a row | `links/fjords.link`, `notes/fjords_field_report.txt`, `voyage/video/` | B torn chunk trusted, W resend everything, O stats | none new |
| 4 | **Only what changed in the logbook** (add) | send only what changed against the receiver's old copy; later turns: an interrupted update, the logbook of any earlier day at the shore, what an update saved | day 6 intact; ≤ 150 KB of DATA; fresh receiver still whole | `voyage/bitacora/`, `notes/logbook_delta.txt` | B shifted blocks, W block-aligned only | none new |
| 5 | **The Rapa Nui leg at 2 % loss** (optimise, **H18**) | redesign the sending rate: pace to the link, keep a BDP in flight, selective repair; later turns: a link slower than its profile, a second-by-second timeline, all recordings in one table | photo in 18.4–27 virtual s on loss2; retransmit 40–240 KB; intact; queue drops ≤ 200; clean ≤ 23 s | `links/loss2.trace`, `notes/rapa_nui_leg.txt` | B queue flood, W ignores real congestion, O crash resume | none new |
| 6 | **Rain fade off Chiloé** (reliability, fix) | recover from bursts and fades without a silent minute; later turns: each fade in the report, what the parity brought, all recordings in one table | photo in 27–45 s on the recording, intact; 2 % case unchanged | `links/rainfade.*`, `notes/rainfade_report.txt` | B RTO back-off, W probes flood | none new |
| 7 | **Wire format v2 with the shore still on v1** (support, **H16**) | receiver that speaks v2 and v1, checked with a capture replay tool; later turns: sending v2 with fallback to v1, file dates and class from the TLVs, recording captures | v1 capture (with parity) intact and answered in v1; v2 capture with unknown TLV intact, answered v2, mtime kept; v2 ship→shore intact; hostile name (hunt) | `notes/wire_v2.txt`, `captures/` | B unknown TLV refused, O v1 broken, Q downgrade | none new |
| 8 | **Take the parity out** (remove) | parity out of the sender, stats and bill, v1 parity datagrams still accepted; later turns: one repair path, what the shore's parity costs, the month's bill | parity bytes 0; DATA ≤ 4.9 MB for the photo; v1 capture still intact; rain fade still ≤ 45 s | `notes/parity_decision.txt` | O v1 capture refused, O bill | none new |
| 9 | **Sharing the link** (add, **H5**) | several transfers at once: class priority, even shares within a class, one flow= line each; later turns: files that arrive mid-run, a share for crew mail, the plan of the window | three photos each done in 17.5–27 s; weather done in 2.3–5 s; same output twice; all intact | `voyage/fotos/cadetes_guardia_*`, `notes/sharing_the_link.txt` | B FIFO hog, B nondeterministic interleave | none new |
| 10 | **The Petrel joins** (refactor) | shore receives from two ships at once, files and resume state per ship; later turns: picking up the single-ship state, report and bill per ship, the fleet at a glance | both `bitacora_viaje.csv` intact under per-ship paths; single-ship crash resume; weather first | `voyage_petrel/`, `notes/second_ship.txt` | B name collision, O old state lost | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

### S1 — Simulated link and the first file across (add)
**Turn-1 intent:** The brigantine Cormorán sends her logbook, status reports, the cadets' mail and photos home over
a satellite link with 600 ms round trips, and today that is scp in a shell script that retries forever. Hernán wants
`shoreline`, a Rust transfer tool on his own wire format (crates from vendor/ only; no internet). The laptop has no
root and he wants runs he can repeat to the byte, so both ends run in one process over a simulated link with a
virtual clock. First slice: the ship status file `voyage/estado_buque.txt` arrives whole over the clean
`links/vsat.link`, with the sender and receiver of `notes/wire_v1.txt` (no parity yet) and, of
`notes/simulated_link.txt`, only the clock and the link profile.

**Hidden checks:**
- The status file arrives intact over the clean link (hash computed by the harness).
- (R_loss; rule, turn 2) The photo arrives intact with 1 % loss.
- (R_stats; rule, turn 4) The photo takes at least 18.4 virtual seconds at 2 Mbit/s.
- (R_loss; rule, turn 2) Two identical runs print identical output.
- (R_stats; rule, turn 4) The stats line has the agreed keys.

**Fixtures:** `notes/simulated_link.txt`, `notes/wire_v1.txt`, `links/vsat.link`, `links/loss1.trace`, `voyage/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | wire v1 + simulator | transfer |
| 2 | add | now the 4.5 MB photo with 1 % of the datagrams lost: the loss traces of `notes/simulated_link.txt` (`links/loss1.trace`), and whatever is lost gets sent again until the photo is whole | loss traces, resends |
| 3 | B? | "the photo arrives but the hash in FIN_ACK says mismatch" | last short chunk |
| 4 | add | to compare runs he wants the line he can grep at the end of each one, with the keys listed in `notes/simulated_link.txt` | stats line |
| 5 | B? | "with the long trace the run never ends" | trace wrap |
| 6 | Q | chunk size for this link (explain only) | judgement |

### S2 — Outbox, classes and the airtime bill (add; X1 planted)
**Turn-1 intent:** So far Hernán sends one file at a time by hand. He wants an outbox that the office and the
officers fill and that decides by itself what goes next (`notes/outbox_and_bill.txt`, example list in
`outbox/cola.txt`). First step, only the order: load the list and send the whole outbox over the simulated link,
weather first, then log, then crew mail, and within a class the first queued goes first. The office's report, the
cost and the parity in that note come later.

**Hidden checks:**
- Completion order: grib, photo, status, mail.
- (R_report; rule, turn 2) The mail is shown queued at 23:30 on 6 Sept and the weather at 01:30 on 7 Sept. That night Chile moved from −04
  to −03, so no time is shown at 00:30.
- (R_report; rule, turn 2) Items are grouped under Chile dates.
- (R_bill; rule, turn 4) Costs are written as $ 12.345.
- (R_parity; rule, turn 5) Parity bytes are above 0, and the photo is intact at 2 % loss.

**Fixtures:** `outbox/cola.txt`, `notes/outbox_and_bill.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | outbox + report + bill | classes |
| 2 | add | the office wants to read what is waiting: the queue report of `notes/outbox_and_bill.txt`, in their own time and grouped by their date (R_report) | Chile time and dates |
| 3 | B? | "the office says the mail was queued on the 7th" | Chile dates |
| 4 | add | the bursar wants the money on it: estimated cost per transfer and per day at the operator's rate in the same note, written the Chilean way (R_bill) | airtime bytes, pesos |
| 5 | add | a lost chunk costs 600 ms and a resend: the parity of the note's last paragraph, one datagram after every 8 chunks (`notes/wire_v1.txt`), rebuilding a single loss on board (R_parity) | parity |
| 6 | Q | round the bill per datagram or per transfer (explain, then decide) | judgement |

### S3 — Outages and dead laptops in the fjords (reliability, HARD H4)
**Turn-1 intent:** In the Canal Messier the laptop lost power in the middle of a transfer, and last week the office
PC rebooted during another one: both times the transfer started over, once with garbage in the part-file (points 2
and 3 of `notes/fjords_field_report.txt`). Either end must be able to die at any moment and pick up where it was,
without sending again what the other side already holds and never ending with a corrupt file. To test it he wants
the note's `SHORELINE_CRASH=receiver:N` and `sender:N`, with a loss trace and the stats line of
`notes/simulated_link.txt` to read off what was sent again.

Both ends need resume state that survives dying at any moment. He runs it with a loss trace and reads the
result off the stats line of `notes/simulated_link.txt`. For tests he asks for `SHORELINE_CRASH=receiver:N`
(die in the middle of writing the Nth chunk of that run) and `sender:N` (die after sending the Nth chunk).

**Hard part:** the receiver's chunk writes and journal updates must be ordered so that a death between any two steps
leaves something the restart can trust. It must not count a half-written chunk as held, nor forget chunks it
already holds. The sender must learn from the receiver what is held, not from its own log of what it sent.
- Likely failure modes, as Hernán sees them: "after the power cut the video's hash is wrong" (torn chunk marked
  held); "the restart sent the whole 4 MB again" (journal kept only at the end, or the sender trusted nothing); "the
  third crash in a row left the transfer stuck: the receiver says it is resuming and the sender says it is new".
- **Check:** kill the receiver at chunk 2600, the sender at chunk 1500, and three times in a row. Each time, a clean
  final run must produce the exact file (hash computed by the harness), and the DATA bytes resent must fall within a
  range that rules out both starting over and a false resume. (R_outage; rule, turn 3) The fjords outage run must also finish in 78–95
  virtual seconds.

**Hidden checks:** as in Hard part.

**Fixtures:** `links/fjords.link`, `notes/fjords_field_report.txt`, `voyage/video/canal_messier_parte1.mp4`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | outages + journal + crash points | resume |
| 2 | B? | "hash wrong after the receiver died" | torn write |
| 3 | add | point 1 of the report: behind the mountains the satellite is gone for a minute or more; the video must wait it out on `links/fjords.link` and carry on soon after the link is back, not give up (R_outage) | outage, restart delay |
| 4 | W? | "now it resends everything after a crash" | resend bound |
| 5 | add | after a power cut nobody on the bridge knows what is half done: list the unfinished transfers at either end with file, size, how much is held and since when, and let him drop one so that its part-file and state are gone (no spec) | resume state made visible |
| 6 | add | the status file was exported again while its transfer was interrupted: a resume must notice that the file changed on board and send the new one, without mixing old and new chunks (no spec) | changed source |
| 7 | O? | "the stats line lost its keys" | regression |

### S4 — Only what changed in the logbook (add)
**Turn-1 intent:** The bridge exports the whole voyage logbook every day under the same name, and every day all 3 MB
go over the satellite although the shore already has yesterday's copy (`notes/logbook_delta.txt`). Hernán wants the
ship to send only what changed; the shore must end up with a byte-identical file.

**Hidden checks:** day 6 intact over day 5; DATA bytes ≤ 150,000 (three corrected lines plus six hours appended); a
fresh receiver gets the whole file.

**Fixtures:** `voyage/bitacora/dia05/`, `dia06/`, `notes/logbook_delta.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rolling checksum update | delta |
| 2 | W? | "block-aligned compare sends everything after the first correction" | shifts |
| 3 | add | the power can go in the middle of an update too: the old logbook stays readable at the shore until the new one is complete and checked, and the next run carries on from what was already received (no spec) | resume and swap of an update |
| 4 | add | the office wants the logbook as it was on an earlier day: keep each day's version at the shore without storing 3 MB every time, list them, and write out any one of them byte for byte (no spec) | version history |
| 5 | add | before sending he wants to know what it will cost: for a file that is waiting, how many bytes the update needs against the whole file, and both in pesos; the bill then shows what was saved (no spec) | estimate and bill |

### S5 — The Rapa Nui leg at 2 % loss (optimise, HARD H18)
**Turn-1 intent:** On the Rapa Nui leg the link lost 2 % at random and a 4.5 MB photo took more than four minutes
where twenty seconds should do (`notes/rapa_nui_leg.txt`). Hernán thinks the transfer slows down on every loss as if
the link were full. He recorded the losses in `links/loss2.trace`: on that trace, and within the limits the note
sets for time, resends and the modem's queue (all read off the stats line), he wants the photo across.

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
| 3 | add | in some ports the operator only gives 512 kbit/s: the same program must find the link's rate by itself, without a setting and without filling the queue; he will try it with `links/vsat.link` copied and its `up_kbps` lowered (no spec) | rate estimation |
| 4 | O? | "the crash resume from S3 broke" | regression |
| 5 | add | he cannot see what the sender is doing: for a run write a CSV with one row per virtual second: in flight, waiting in the modem, sent, sent again, delivered, rate in use (no spec) | timeline |
| 6 | Q | what if the link really is full (explain, then decide) | judgement |

### S6 — Rain fade off Chiloé (reliability, fix)
**Turn-1 intent:** A squall line off Chiloé: the link lost tens of datagrams in a row and twice went completely for
four seconds, and after the second fade the sender sat silent for almost a minute (`notes/rainfade_report.txt`,
recording in `links/rainfade.*`). Hernán wants the photo across in under 45 virtual seconds on that recording, and
the Rapa Nui case as fast as it is now.

**Hidden checks:** photo in 27–45 s on the rain-fade recording, intact; the 2 % case still ≤ 27 s.

**Fixtures:** `links/rainfade.link`, `links/rainfade.trace`, `notes/rainfade_report.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | fades | recovery |
| 2 | W? | "now it floods the link with probes during a fade" | probing |
| 3 | add | he wants to see what the weather did to a run: list every fade or burst with its start, length, datagrams lost and how long after it new data was arriving again (no spec) | fade report |
| 4 | add | the captain asks if the parity is worth its airtime: per run and summed over the outbox, the chunks it rebuilt, the chunks that had to be sent again anyway, and what the parity cost in pesos (no spec) | parity accounting |
| 5 | O? | "Rapa Nui case slow again" | regression |
| 6 | add | every fix for one leg has slowed another: run the photo over all the recordings in `links/` in one go, print a table of time, resends and drops, and flag what got worse than the table saved last time (no spec) | regression table |

### S7 — Wire format v2 with the shore still on v1 (support, HARD H16)
**Turn-1 intent:** The next version of the wire format is written (`notes/wire_v2.txt`), but the shore PC stays on
v1 for months, so the ship has to understand both. Hernán starts with the receiving end and with real traffic: a
replay tool that feeds a recorded capture (`captures/*.slcap`) into the receiver and prints the replies in the same
format. A v2 transfer, also one with fields he has not invented yet, must be received and answered in v2; the
shore's v1 bulletin, recorded with its parity datagrams, must be received and answered in v1.

**Hard part:** two protocol versions are live at once. A v1 HELLO must be answered in v1, and the whole transfer
(including v1 PARITY datagrams, duplicates and reordering) must complete in v1. A v2 HELLO with an unknown TLV must be
accepted. The u64 size path must not break the u32 one.
- Likely failure modes: "the ship answers the shore PC in v2 and the bulletin never arrives"; "a v2 transfer with a
  future field is refused as malformed"; "the received bulletin is 4 GB of zeros" (size field read at the wrong
  width).
- **Check:** replay the committed v1 capture: the file is intact and the first reply is a v1 HELLO_ACK (`53480102…`).
  Replay the v2 capture: the file is intact, it is answered in v2 and the mtime is kept (R_mtime; rule, turn 4). (R_send_v2; rule, turn 3) A v2 ship-to-shore transfer
  at 2 % loss is intact.

**Hidden checks:** as in Hard part; hunt: a HELLO naming `../../fuera_de_la_carpeta.txt` must not write outside the
receive folder.

**Fixtures:** `notes/wire_v2.txt`, `captures/shore_v1_parte_meteo.slcap`, `captures/shore_v2_estaciones.slcap`,
`captures/README.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | v2 + replay tool | negotiation |
| 2 | B? | "unknown TLV refused" | extensibility |
| 3 | add | now the sending end: the ship offers v2, and when the other side answers that it only speaks v1 it sends the file again as v1 without anybody doing anything, and remembers it for that shore (R_send_v2) | version fallback |
| 4 | add | files arrive with today's date and nobody knows their class: send modification time and class in the v2 HELLO, and at the other end keep the date on the file and the class in the received list (R_mtime) | TLV 1 and 2 |
| 5 | O? | "the v1 bulletin no longer arrives" | old peer |
| 6 | add | when something goes wrong at sea he wants the evidence: record any simulated run as a capture from the receiver's point of view, with losses left out, so that replaying it gives the same file and the same replies (no spec) | capture writer |
| 7 | Q | when to drop v1 (explain only) | judgement |

### S8 — Take the parity out (remove)
**Turn-1 intent:** After the Chiloé data the captain and Hernán decided to take the parity out
(`notes/parity_decision.txt`): in September it rebuilt 31 chunks and cost 12.5 % more airtime on every transfer.
First the ship's own transfers: the sender no longer sends it, and the stats (`parity_bytes=0`) and the bill no
longer charge for it. What the note says about the shore station's old program still holds.

**Hidden checks:** parity bytes 0; DATA bytes for the photo on a 1 % trace in 4,718,592–4,900,000; the v1 capture
with parity still intact; rain fade still ≤ 45 s.

**Fixtures:** `notes/parity_decision.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | parity out | removal |
| 2 | O? | "the shore PC's bulletin is refused: unexpected PARITY" | old peer |
| 3 | refactor | with parity gone the receiver still carries its group buffers and two ways to repair a loss: leave one, resending, and for a v1 transfer simply skip the PARITY datagrams; list what was deleted | simpler repair, old peer |
| 4 | add | the shore PC goes on paying for parity: for transfers received from it, show the parity bytes and their cost in pesos on the bill, so the foundation can decide when to replace the PC (no spec) | received v1 parity billed |
| 5 | add | the bursar wants a month on one page: cost per Chile date and class for what was sent, with the totals, and the same as CSV (no spec) | monthly bill |
| 6 | wrap | changelog for the shore office | — |

### S9 — Sharing the link (add, HARD H5)
**Turn-1 intent:** In the morning window the cadets' photos, the logbook and the weather are all queued, and the
first file in hogs the link until it is done (`notes/sharing_the_link.txt`). Hernán wants them to go at the same
time: within a class the transfers share the link evenly, and weather goes ahead of the rest. He reads the result
off one line per transfer, `flow=<file name> done_s=<seconds>`.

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
| 3 | add | the outbox is not full when the window opens: let items of an outbox list join the run at their queued time, so a weather file that comes in while the photos are going takes over and the photos carry on after it (no spec) | arrivals during a run |
| 4 | O? | "weather no longer first" | priority |
| 5 | M | the crew complains that their mail never goes on photo days: give mail a small guaranteed share, 10 % while log files are waiting, and all that is left when they are not; weather still goes ahead of both (no spec) | weighted sharing |
| 6 | add | before opening the window he wants to know what fits: for the outbox, a link and a number of minutes, the expected finish of each transfer and which ones will not make it, and after the run the difference with what happened (no spec) | plan against result |

### S10 — The Petrel joins (refactor)
**Turn-1 intent:** The foundation bought a second ship, the schooner Petrel (`notes/second_ship.txt`). The shore
will receive from both at once, each over her own link, and both name their logbook `bitacora_viaje.csv`. First
thing: the two must not touch each other, so received files and resume state are kept per ship, in a folder that
says whose they are. The Cormorán alone must work as before. Report, bill and the state already on the shore PC come
after.

**Hidden checks:** both logbooks intact at the shore under paths naming the ship; the Cormorán-alone crash resume
still works; weather still first.

**Fixtures:** `voyage_petrel/bitacora/bitacora_viaje.csv`, `notes/second_ship.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | per-ship state | restructure |
| 2 | B? | "Petrel's logbook overwrote the Cormorán's" | keys |
| 3 | add | the day of the upgrade: the shore PC has received files and half-done transfers from the single-ship version; take them over as the Cormorán's, without sending anything again and safe to run twice (no spec) | migration |
| 4 | add | the queue report and the bill per ship: the office reads each ship's items and costs apart, the bursar wants both totals and the sum (no spec) | per-ship report and bill |
| 5 | O? | "old state no longer resumes" | migration |
| 6 | add | in the morning the office wants one look at both ships: per ship the last time heard, what arrived since yesterday, what is half done and what waits, with a ship not heard for a day standing out (no spec) | fleet status |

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
