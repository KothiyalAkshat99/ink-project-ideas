# labelspool — specimen label spooler for a hospital lab's Zebra printers: labelling rules, pools, failover, crash safety, traces, reprint audit (Go, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#27`; audit KEEP: specimen rules and
the label audit are the core, not pooling; raw 9100 has no acknowledgement, so the promise is "no lost labels,
possible duplicates flagged UNCERTAIN", never "no doubled labels"; fake printers and injected downs, no timing) ·
**Domain:** clinical lab informatics (sys · daemon) · **Depth:** 4/5 · **Card id:** `labelspool`

**Persona:** Rosa Ccori Mendoza (she), 41, lab systems engineer at the central laboratory of a public teaching
hospital in Lima (the hospital, its staff, its committee and every patient are fictional). She studied systems
engineering and has spent nine years in hospital IT. For the last four she has owned the lab's LIS integrations and
the label middleware, a Delphi program nobody else dares to touch. She writes Go: she learnt it to replace the
middleware's HL7 bridge, and she keeps her code small and tested. She knows phlebotomy practice from standing next
to the windows at 06:30. Her weak spots:

- She trusts that a successful TCP write means a printed label. That is how the old middleware behaved, and it is
  why the drill night went wrong.
- She tests with the ASCII names in her fixtures, so a byte-length cut splits Ñ in half.
- She believes one lock per printer is enough to keep an order's labels together. It is not, when eight windows
  submit at once and orders are queued label by label.

**Why not an existing tool:** CUPS raw queues with printer classes already pool and fail over across
`socket://host:9100`. LPrint is a label-printer spooler, dimagi/zprintspool is a raw ZPL spooler, and BarTender or
NiceLabel sell label management. None of them knows a lab's specimen rules: order of draw, tube grouping by section,
gel-tube capacity, the specimen id with its daily sequence and check character, or a name line with two Spanish
surnames cut at 26 characters. None keeps an audit of which tube got which label, through which rule and which
printer, with every reprint. Pooling is the easy part. The rules and the audit are what the lab needs.

**How Lima shapes the product:**
- Peruvian names carry two surnames and Ñ or accents (Ñahui, Zúñiga, Ibáñez). Labels are UTF-8 (^CI28), and the
  26-character name line is cut by characters.
- The national earthquake drill (simulacro nacional) cuts the building's power. That night is the H4 field report.
- At 06:30 the eight windows of toma de muestras open together, and company check-up groups arrive in bursts
  (H5).
- The network grows into a collection site in Comas, a district in the north of Lima (s9).
- Lima time (UTC−05, no DST) decides the specimen id's date and when the daily sequence restarts.
- Labels, notes and LIS codes are in Spanish.

## Stack

**Language / toolchain:** Go 1.22+ standard library only: `net` (raw TCP to printers, the control port), `bufio`,
`encoding/csv`, `encoding/json`, `os`, `sync`. `go test`. `go.mod` has no requirements. The journal is the program's
own append-only file. One command `labelspool` under `cmd/`, with packages for the rules, ZPL, routing, the journal
and the control protocol.

| Library (pinned) | Why (one line) | From |
|---|---|---|
| none | stdlib only (no database, no CLI framework) | — |

**Kept hand-written (the measurable core):** tube grouping and order of draw, specimen ids with the check
character, ZPL rendering, routing and the per-pool round robin, the ~HS status parser, the journal with the
UNCERTAIN rule, the fair window scheduler and the seeded simulation, both control protocols, the trace and the
reprint audit.

**System libraries:** none. **Size:** binary ≈ 6 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go standard library only |
| Run offline | PASS | order CSVs in; printers and the control port on localhost in the checks |
| Assets obtainable | PASS | everything generated or written for the card (test catalogue, orders, printers, notes) |
| Testable objectively | PASS | a reference in the generator defines every stream, reply, trace and audit. Fake printers (localhost listeners that answer ~HS and record bytes) make crash and concurrency checks deterministic properties. A mini spooler written from the notes reproduced all four batch truths through the fake printers |
| Size | PASS | 0.63 MB committed |
| Growth | PASS | rules → printers and v1 → crash safety → fairness → downs → v2 → removal → trace → two sites → reprints |

## Assets

**Where the persona keeps it:** `ordenes/`, `config/`, `data/`, `control/`, `reimpresiones/`, `notes/` in the
project folder.
**Local set:** `assets/labelspool/` (see `ASSETS.md`). Regenerate with `python3 -I gen/build_all.py` (stdlib, ~3 s).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| Test catalogue (33 tests, 8 tube types, 7 sections) | written for the card | 1 KB | s1– |
| Orders: 14 Aug (64), the 15 Aug batch (420), the 15 Sep morning (600, with window and arrival; plus one file per window), the two-site batch of 22 Dec (460) | generated | 0.24 MB | s1–s10 |
| Printers: central (40 in 9 pools), two sites (64), routing rules, supervisors | written for the card | 8 KB | s2, s9, s10 |
| Recorded LIS sessions: v1 (12 requests), v2 example (7) | generated | 2 KB | s2, s6 |
| Reprint requests (19) | generated | 1 KB | s10 |
| Rosa's notes: labelling rules + ZPL, printers and v1, Jorge's drill note, the morning queue + simulation formula, v2, the committee's report, traceability, Sede Comas, reprints | written for the card | 12 KB | s1–s10 |
| `check_inputs/tools/fakeprinters.py`, `lineclient.py` | written for the card, never staged | 6 KB | checks |
| `check_inputs/down/` (two down schedules), `check_inputs/bad/` (a broken export, an unknown test) | generated, never staged | 6 KB | s1, s5, s8 |
| `truth/` | reference | 0.4 MB | all checks |

## Product thinking

**Vision.** Every tube gets exactly the label the rules give, from a printer next to the phlebotomist, whatever
happens to the power, the network or the morning queue. Every label can be traced back to its order and rules.

**Who uses it and why.**
- Rosa builds and runs it.
- Phlebotomists at the eight windows and on the wards use the labels.
- Reception handles UNCERTAIN lists and reprints.
- The quality committee and the auditors read the traces and the reprint audit.
- The LIS (old and new) talks to it.

**Core domain model.**
- `Test` (code, tube, section), `Order` (patient, servicio, priority, tests, collection time, window, site).
- `Label` (specimen id, tube, tests, rule), `Part` (order × pool, labels in order of draw).
- `Printer` (id, pool, host, model, site), `Pool` (round robin, fallback), `Status` (~HS flags).
- `Journal` (steps: assigned, sending, sent), `Uncertain`, `Held`, `Rule` (id, priority, pool, conditions).
- `Trace` (attempts), `Reprint` (n, user, reason, supervisor), `Audit`.

**Hard technical cores.**
- Rules that must be byte-exact.
- Crash safety without an acknowledgement from the printer.
- Fairness and part integrity under concurrent submitters.
- Status-driven failover.
- A second control protocol beside an old one.
- Traceability that survives a routing refactor.

**Done at month 10.** `labelspool` runs as the lab's daemon for two sites and 64 printers. It speaks v1 and v2,
never loses a label across a crash, keeps every order's tubes together under the morning rush, fails over by
status, and answers every audit question with a trace or the reprint audit.

**Prompt guards.** Turn 1 of every session names the files and the build commands. Prompts quote what Rosa sees (a
tube without a label, a printer's queue, a LIS error, a committee report), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s7): ward copies.** Dr. Salas asked for them. The committee's adverse-event report removes them.
- **X2 (s2 → s3): write = printed.** True enough until the power is cut between send and journal.
- **X3 (s2 → s4): a lock per printer.** Keeps labels whole, but not orders whole.
- **X4 (s2 → s9): routing in code.** Fine for one lab; the second site needs a rules file with the same rule ids.

**Test surface (GUESSES until built):**
- `labelspool render --orders F`
- `labelspool run --orders F --printers F --journal D [--rules F]`
- `labelspool held|uncertain --journal D [--csv]`
- `labelspool trace --journal D --csv ID`
- `labelspool simulate --orders F --printers F --seed N --parts-csv|--windows-csv`
- `labelspool serve --printers F --journal D --listen ADDR`
- `labelspool submit --to ADDR --orders F`
- `labelspool drain --to ADDR`
- `labelspool reprint --journal D --printers F --supervisors F --at T --user U --reason R [--supervisor C] ID`
- `labelspool audit --journal D --csv`
- test hook `LABELSPOOL_KILL_AT_STEP=k`
- `go test ./...`

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Labels by the rules** (add) | replace the old label middleware with her own spooler; first render the labels of one export by E1–E8, no printing (unknown codes turn 2, tube list turn 4) | 166 labels byte-exact; unknown test named; broken export | `ordenes/ordenes_2025-08-14.csv`, `data/pruebas.csv`, `notes/reglas_rotulado.md` | add unknown codes, B Ñ cut in half, B sequence after midnight, add tube list | none |
| 2 | **Forty printers and the old LIS** (add; X1–X4 planted) | print the day's batch on the 40 printers: routing, a part per order and pool, round robin, journal (ward copies turn 2, v1 daemon turn 4) | streams exact (with copies); TOM01 bytes; v1 session exact | `config/printers.csv`, `ordenes/lote_2025-08-15.csv`, `control/lis_v1_2025-08-15.txt`, `notes/impresoras.md` | add ward copies, B order split, add v1 daemon, Q journal | none |
| 3 | **The simulacro power cut** (reliability, **H4**; X2) | nothing lost after a crash: journal before and after send, UNCERTAIN, kill hook (reception's check-off turn 4) | killed at 4 steps: none lost; duplicates flagged | `notes/simulacro_2025-08-15.txt` | B new specimen id on resume, Q, add check-off at reception | none |
| 4 | **The morning queue** (optimise, **H5**; X3) | windows served in turn, eight submitting at once without mixing orders ; drain (simulation turn 3) | simulation exact ×2; windows exact; 719 parts whole and ordered live | `ordenes/manana_2025-09-15.csv`, `ordenes/ventanilla_*.csv`, `notes/cola_manana.md` | B labels interleaved, add simulation, Q | none |
| 5 | **Printers that go down** (add) | ~HS flags, next printer, then the fallback pool (held list turn 3, state of the printers turn 4) | streams with 7 downs exact; held list exact | `notes/impresoras.md` | B paused not read, add held list, add printer overview, B fallback chained | none |
| 6 | **Control protocol v2** (support, **H16**) | JSON lines beside v1 | v2 session exact; v1 session unchanged | `control/lis_v2_ejemplo.jsonl`, `notes/protocolo_v2.md` | B v1 sniffed as v2 | none |
| 7 | **No more ward copies** (remove; X1) | remove copies everywhere | streams without copies; help clean | `notes/comite_calidad_2025-11-03.txt` | O SALA printers still in rotation | none |
| 8 | **Every label traced** (add, **H13**) | trace command | ten traces exact | `notes/trazabilidad.md` | B fallback attempt missing | none |
| 9 | **Sede Comas** (refactor; X4) | rules file, two sites, 64 printers (trying out a rules file turn 3) | two-site streams exact; central unchanged | `config/printers_2sedes.csv`, `config/reglas_ruteo.conf`, `ordenes/lote_sedes_2025-12-22.csv`, `notes/sede_comas.md` | B first line wins, add dry run of the rules, O central config | none |
| 10 | **Reprints and their audit** (add) | reprint one label, marked and numbered, supervisor code from the third on (audit turn 2, monthly summary turn 4) | audit exact; reprint streams exact | `reimpresiones/reimpresiones_2025-08-15.csv`, `config/supervisores.csv`, `notes/reimpresiones.md` | add audit, B refusal not audited, add monthly summary | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Labels by the rules (add)
**Turn-1 intent:** every tube label in the hospital lab goes through an old Delphi middleware nobody else dares to
touch, and it keeps no record of which tube got which label, so Rosa is replacing it with her own label spooler in Go,
`labelspool`. First step, without printing yet: render the tube labels of one order export
(`ordenes/ordenes_2025-08-14.csv`) by the rules in `notes/reglas_rotulado.md` with the catalogue (`data/pruebas.csv`),
as the ZPL in the note.

**Hidden checks:** all 166 labels byte-exact. (R_unknown, turn 2) an unknown test code is named. Hunt: a broken export does not
crash.

**Fixtures:** `ordenes/ordenes_2025-08-14.csv`, `data/pruebas.csv`, `notes/reglas_rotulado.md`; check-only
`check_inputs/bad/prueba_desconocida.csv`, `check_inputs/bad/ordenes_rotas.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | rules + ZPL | render |
| 2 | add | an order came with a test code that is not in the catalogue: refuse that order and name the code, still render the rest | R_unknown |
| 3 | B? | "Ñahui's label prints a broken character at the end of the name" | characters, not bytes |
| 4 | add | the phlebotomists at the windows want to lay out the tubes before the labels come: a short list per order, patient and how many tubes of each type, in order of draw | tube list (no spec) |

### S2 — Forty printers and the old LIS (add; X1–X4 planted)
**Turn-1 intent:** on 15 August the labels have to come out of the printers, not into a folder. Print that day's
export (`ordenes/lote_2025-08-15.csv`) on the 40 printers in `config/printers.csv` with the routing and printer rules
of `notes/impresoras.md`: each order's labels for a pool together on one printer, the pool's printers taking turns,
and a journal of what was sent. Dr. Salas's ward copies and the old LIS come after that, and a printer that is down is
a problem for another day.

**Hidden checks:**
- Every printer's received labels exactly (`s2.streams`, which also accepts the post-s7 streams).
- TOM01's bytes exactly.
- (R_v1, turn 4) The v1 session's replies exactly.

**Fixtures:** `config/printers.csv`, `ordenes/lote_2025-08-15.csv`, `control/lis_v1_2025-08-15.txt`,
`notes/impresoras.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | batch to pools + journal | streams |
| 2 | add | Dr. Salas's request: urgent ward orders print a COPIA SALA set on the ward's own printer, as in the note | R_copy |
| 3 | B? | "the tubes of one patient came out of two printers" | part integrity |
| 4 | add | until now somebody exports a file; the old LIS can send each order itself. A daemon that speaks its v1 protocol, with the recorded session `control/lis_v1_2025-08-15.txt` as the example of what it sends and expects back | R_v1: v1 session |
| 5 | Q | what is in the journal after a batch and what it can be used for (explain) | journal |

### S3 — The simulacro power cut (reliability, H4; X2)
**Turn-1 intent:** Jorge's note (`notes/simulacro_2025-08-15.txt`): power cut during the national drill, the
spooler died mid-queue, two tubes had no label and one got two. No label may ever be lost. A label that may have
printed is printed again and listed UNCERTAIN, and specimen ids never change. Rosa asks for an environment-variable
hook that kills the spooler at journal step k, so she can test the restart on her desk.

**Hard part:** raw 9100 has no acknowledgement, so between "bytes written" and "journal says sent" there is always
a window. The journal must record the intent before sending ("sending part X to P") and the result after. On
restart every part with an intent but no result is resent and its labels are flagged. Specimen ids must be
journalled when assigned, not recomputed, or a resumed run hands out new ids. The journal write itself can be torn
by the kill.

Likely failures as Rosa sees them:
- After the restart some emergency tubes still have no label: parts marked sent before sending.
- Reception gets two identical labels and no warning.
- The resumed run prints labels with new specimen ids that the LIS has never seen.

**Check:** the 15 August batch, killed at journal steps 1, 3, 17 and 250 and run again on the same journal:
- the set of specimen ids the fake printers received equals every id of the batch;
- every id received more than once is on the product's UNCERTAIN list.

The fake printers record bytes, so duplicates are counted, not guessed.

**Fixtures:** `notes/simulacro_2025-08-15.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | journal + resend + UNCERTAIN + hook | H4 |
| 2 | B? | "after the restart the tube of order 250815112 has a different id" | ids journalled |
| 3 | Q | what reception should do with the UNCERTAIN list (explain) | judgement |
| 4 | add | reception works through the UNCERTAIN list with the tubes in hand: let them mark a label as found once, found twice or missing, with who and when; what is still open stays on the list after another restart | check-off kept in the journal (no spec) |

### S4 — The morning queue (optimise, H5; X3)
**Turn-1 intent:** on Mondays a company group of forty orders at one window blocks the other seven, and since 06:30 is
when all eight windows submit to the daemon (the v1 lines of `notes/impresoras.md`) at once, that is eight waiting
rooms. The daemon should serve the windows of a pool in turn, and with all eight sending orders at the same time each
order's labels must still come out together, in order of draw, on one printer (end of `notes/cola_manana.md`; one file
per window in `ordenes/ventanilla_*`). A drain command takes no new orders and returns once everything queued is
printed. The simulation in the note is for later.

- the pool to serve windows in turn;
- a seeded simulation of a morning (`ordenes/manana_2025-09-15.csv`, the printing-time formula in the note) to size
  the TOMA pool;
- the daemon to keep every order's part whole and in order of draw with eight clients submitting at once (one file
  per window);
- a drain command.

**Hard part:**
- **Fairness.** Turn-taking between windows changes who waits. First-come-first-served lets the group's 40 orders
  hold everyone, and the round-robin pointer must be per pool.
- **Determinism.** The simulation is exact only if ties are broken as the note says: completions, then arrivals,
  then assignments, with the lowest free printer.
- **Concurrency.** With eight submitters, a part must be dispatched as a unit. One lock per printer while queueing
  label by label lets two orders' labels interleave on one printer, or splits a part across two printers when the
  first goes busy.

Likely failures as Rosa sees them:
- A phlebotomist at window 5 gets the first two tubes of her patient, then someone else's, then the third.
- The simulated waits at window 3 look fine while the others wait 12 s.
- Two runs with the same seed differ.

**Check:**
- (R_sim, turn 3) The simulation for seeds 7 and 8, exact per part.
- (R_sim, turn 3) Per-window waits exact.
- Live, with 8 concurrent submitters: for every order and pool, the tube codes in received order equal the order of
  draw, on one printer, back to back (csv-equal over 719 parts).

**Fixtures:** `ordenes/manana_2025-09-15.csv`, `ordenes/ventanilla_1_2025-09-15.csv` … `ventanilla_8_2025-09-15.csv`,
`notes/cola_manana.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | fair pools + simulation + concurrent daemon | H5 |
| 2 | B? | "window 6's labels came out mixed with window 2's" | part integrity |
| 3 | add | she has to say how many printers TOMA needs before anybody buys one: simulate a whole morning (`ordenes/manana_2025-09-15.csv`) with the printing times and the order of events in the note, repeatable from a seed, with the waits per window | R_sim: deterministic simulation |
| 4 | add | from the simulation, the smallest TOMA pool that keeps every window under a wait she gives: try the sizes, with the waits per window for each, also for a Monday with two groups | sizing report (no spec) |

### S5 — Printers that go down (add)
**Turn-1 intent:** printers run out of paper or ribbon, get paused, stand with the head up or vanish from the network,
and today their labels are simply gone. Read the ~HS flags as `notes/impresoras.md` says; when a printer is down the
order's part goes to the next one of the pool, and to the fallback pool when the whole pool is down.

**Hidden checks:**
- Streams with seven printers going down exactly.
- With MICRO and HOSP down: the streams exactly; the 86 held parts exactly (R_held, turn 3).

**Fixtures:** none new (fake printer schedules are check-only: `check_inputs/down/`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | status-driven failover | streams |
| 2 | B? | "UCI04 was paused and still got a part" | the pause flag |
| 3 | add | with MICRO and HOSP both down some orders had nowhere to go and nobody knew which: those parts are held and listed, and once a printer is back the held ones can be printed from that list | R_held: held list; release (no spec) |
| 4 | add | Jorge wants one look at all forty before the windows open: every printer with its pool and place, up or down and why, and the pools with fewer than two left | printer overview (no spec) |
| 5 | Q | why a printer that gets paper again in the middle of a run is not used until the next one (explain) | down for the run |

### S6 — Control protocol v2 (support, H16)
**Turn-1 intent:** the new LIS speaks v2 to the daemon (`notes/protocolo_v2.md`, example session
`control/lis_v2_ejemplo.jsonl`). The old LIS keeps sending its v1 lines to the same port until 2026.

**Hard part:**
- One port, two protocols, chosen by the first line. A v1 PRINT line must never be mistaken for JSON, and a v2
  connection must never fall back to v1 parsing.
- v2 replies are compact JSON with a fixed key order, so encoding a Go map gives a different order.
- Specimen ids, errors and statuses must come from the same core for both protocols. The v1 replies must stay byte
  for byte what the old LIS parses.

Likely failures as Rosa sees them:
- The old LIS logs "respuesta inválida" after the upgrade.
- v2 replies carry keys in random order.
- An unknown v2 op crashes the connection.

**Check:**
- The v2 session (played after the v1 session on the same daemon) gets exactly the expected replies.
- The v1 session replayed against the v2 daemon gets exactly the old replies.

**Fixtures:** `control/lis_v2_ejemplo.jsonl`, `notes/protocolo_v2.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | v2 beside v1 | H16 |
| 2 | O? | "the old LIS gets ERR FIELDS for everything" | v1 unchanged |

### S7 — No more ward copies (remove; X1)
**Turn-1 intent:** the quality committee's adverse-event report (`notes/comite_calidad_2025-11-03.txt`): a ward copy
was stuck on another patient's tube. Labels print only where the sample is taken. Copies come out of the code and
the config, and the SALA printers receive nothing.

**Hidden checks:** the 15 August streams without copies; the help no longer offers them.

**Fixtures:** `notes/comite_calidad_2025-11-03.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove ward copies | streams |
| 2 | O? | "SCIR1 still gets ~HS polls" | leftovers |

### S8 — Every label traced (add, H13)
**Turn-1 intent:** for the ISO 15189 audit (`notes/trazabilidad.md`): `trace <specimen>` shows the order, the label
rule, the routing rule, every printer tried with its outcome, and whether the label is UNCERTAIN.

**Hard part:** the trace must be built from what happened, not recomputed from the rules today. The attempts come
from the journal, in order, with outcomes from the actual ~HS reply or the refused connection. The label rule must
say which tube grouping made this label (a split gel tube is E2 even when its first tube is E1). A fallback to
another pool must show the attempts in the first pool.

Likely failures as Rosa sees them:
- The auditor sees "printed on EME01" for a UCI tube with no reason why.
- A split gel tube shows E1.
- The trace for a resent label does not say UNCERTAIN.

**Check:** ten traces from the run with seven printers down, exactly. They include a part that tried UCI04 (paused)
and UCI01 (head up) and printed on EME01, three gel splits and blood culture bottles.

**Fixtures:** `notes/trazabilidad.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | trace | H13 |
| 2 | B? | "the trace of 250815006239 shows only EME01" | attempts from the journal |

### S9 — Sede Comas (refactor; X4)
**Turn-1 intent:** the network opens a collection site in Comas with 24 printers, and tubes drawn there must get their
labels there. `notes/sede_comas.md` has the plan: printers and orders now carry their site
(`config/printers_2sedes.csv`, `ordenes/lote_sedes_2025-12-22.csv`) and the routing moves out of the code into a rules
file, `config/reglas_ruteo.conf`. Print the two-site batch of 22 December with it.

**Hidden checks:** the two-site batch exactly (the lowest priority number wins, not the first line: C1 sends Comas
micro to COMAS-MICRO); the central batch unchanged.

**Fixtures:** `config/printers_2sedes.csv`, `config/reglas_ruteo.conf`, `ordenes/lote_sedes_2025-12-22.csv`,
`notes/sede_comas.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | rules file, sites | streams |
| 2 | B? | "Comas urine cultures print in the central lab" | priority order |
| 3 | add | Jorge will edit that file, and a wrong line sends tubes to another district: let him try a rules file on a batch without printing, with the rule and pool each part would get, the parts that would change against the current file, and the rules that never apply or name a pool without printers | dry run and check of the rules (no spec) |
| 4 | O? | "the central config without rules fails to start" | built-in rules |

### S10 — Reprints and their audit (add)
**Turn-1 intent:** reception reprints labels that came out damaged or got lost, today by printing the whole order
again. One label at a time, by its specimen id, to the pool it first went to and marked REIMPRESION with its number,
so nobody takes it for the original; from the third one on it needs a supervisor's code (`notes/reimpresiones.md`,
`config/supervisores.csv`). Try it with the requests in `reimpresiones/reimpresiones_2025-08-15.csv`.

**Hidden checks:** (R_audit, turn 2) the audit of 19 requests exactly (2 refused as A2); the reprinted labels on the right printers
with the right numbers.

**Fixtures:** `reimpresiones/reimpresiones_2025-08-15.csv`, `config/supervisores.csv`, `notes/reimpresiones.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | reprint + audit | audit |
| 2 | add | the quality committee asks who reprinted what: the audit list from the note, one line per request | R_audit |
| 3 | B? | "the refused reprint is not in the audit" | refusals audited |
| 4 | add | for the committee meeting: reprints per month by reason, by user and by the printer the label first came from, so a bad printer shows, and the labels reprinted more than twice | reprint summary (no spec) |

## Concerns

- **Fake printers:** the checks start `check_inputs/tools/fakeprinters.py` (localhost 39100+i) and play sessions with
  `lineclient.py` on 127.0.0.1:39300. Both are check tools, never staged. A mini spooler written only from the
  notes reproduced the plain, copies, downs and held-scenario streams through them (2026-12-14).
- **H4 is a property, not a fixed stream:** where the kill lands decides which labels repeat. The checks compare the
  set of received ids (exact) and the duplicates against the product's own UNCERTAIN list. They never compare
  against a fixed duplicate count.
- **H5 live check:** specimen ids depend on arrival order under concurrency, so the live check compares tube order
  and contiguity per part, never ids. The exact fairness check is the seeded simulation.
- **Removal (s7):** `s2.streams` accepts the streams with copies or without.
- **Names:** random combinations of common Peruvian given names and surnames, not real people. HC numbers are
  random.
