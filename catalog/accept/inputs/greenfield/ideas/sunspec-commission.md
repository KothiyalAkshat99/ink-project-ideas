# sunspec-commission — inverter Modbus commissioning tool with its own device simulator (TypeScript 5.6 / Node 22, node:test; typescript + @types/node from s1, yaml from s4; hand-written Modbus TCP and RTU; offline, no web)

**Status:** new (new50 card #23, built 2026-12-12 from the audited proposal; audit verdict PASS, M1/M2 and the
set-level arc fixes applied) · **Domain:** energy / solar operations and maintenance · **Depth:** 4/5 · **Shape:**
device tooling + CLI with a simulator the persona lives with

**Persona:** Tamsin Adebayo, 38, senior commissioning engineer at Fenwright Solar Services, a 22-person O&M
contractor in Leeds (fictional) that looks after about 80 commercial rooftop arrays: schools, cold stores,
distribution sheds, a few surgeries. Four inverter brands across the fleet, more arriving with each contract. Today a
commissioning visit is a laptop with one vendor tool per brand, modpoll for anything the vendor tool can't show, and a
paper checklist the client signs. She has written the small Node scripts that run on the company's site data loggers
for years, so TypeScript on Node is her obvious choice; she knows Modbus framing by heart and reads the SunSpec model
JSON directly rather than trusting vendor PDFs. Practical, a bit impatient with tools that hide what they put on the
wire, and very careful about anything that writes to a live inverter.

**Why not an existing tool:** the open-source neighbours (pysunspec2 in Python, the Rust `sunspec` crates, small C
test tools) are libraries: they decode models, but there is no commissioning workflow around them (site sheets,
guarded writes with read-back and a log, a signed-off report, a whole-site check, non-SunSpec brands by map file).
The vendor tools each speak one brand and print nothing she can file. She wants one offline tool for every brand,
plus a simulator so she can rehearse a site in the office from the register captures she brings back.

## Stack

**Language / toolchain:** TypeScript 5.6.3 compiled with `tsc` to `dist/`, Node.js 22 LTS, tests with `node:test`
(`node --test dist/`). npm with an offline cache: `npm ci --offline --no-audit --no-fund`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| typescript 5.6.3 (dev) | the compiler; strict mode, ES2022 target, Node16 modules | `vendor/npm-cache` | s1 |
| @types/node 22.10.2 (dev, + undici-types 6.20.0) | typings for `node:net`, `node:fs`, `node:tty`, `node:crypto`, `node:test` | `vendor/npm-cache` | s1 |
| yaml 2.6.1 | the commissioning sheets and (s10) the register map files are YAML she writes by hand; `yaml` keeps line numbers for error messages and has no dependencies | `vendor/npm-cache` | s4 |

**Kept hand-written (the measurable core):** Modbus TCP framing (MBAP, transaction ids, exceptions), Modbus RTU
framing (CRC-16, frame boundaries by function code and length), the device simulator on both transports, the SunSpec
model walker and decoder (types, scale factors, not-implemented sentinels, repeating groups), the sheet comparison,
guarded writes, the report fingerprint (`node:crypto` SHA-256), the per-gateway scheduler with rate limits and
retries. No Modbus package (`modbus-serial`, `jsmodbus`) and no `serialport` (native addon, nothing to build offline):
Tamsin's s1 intent gives the reason (the npm Modbus packages she tried mix 0- and 1-based addressing and swallow
exception codes), and s10 opens the serial device path with `node:fs` / `node:tty` (line settings done once with
`stty`).

**System libraries:** none. **System packages:** none (python3 is only needed by the persona's own
`tools/ptypair.py` helper and by the QA device emulator; both are stdlib Python 3, present on the machine).

**Vendoring:** `vendor/npm-cache` filled with `npm cache add` of the pinned tarballs before s1 (yaml added before s4);
`npm ci --offline` in every session. `node_modules/`, `dist/` and `vendor/` are gitignored; `package.json` and
`package-lock.json` tracked.

**Growth set:** s1 typescript, @types/node (+ undici-types). s4: the tester adds `yaml@2.6.1` (the s4 message says it
was added for the sheets). Nothing else in any session: the site scheduler (s7), the RTU transport (s10) and the map
loader (s10) use Node built-ins only.

**Size:** `vendor/npm-cache` ≈ 9 MB (≈ 10 MB from s4), `node_modules` ≈ 30 MB, both gitignored. Tracked repo < 2 MB.
Tamsin's `commissioning/` folder (≈ 0.7 MB) sits next to the project, gitignored.

## Feasibility

**Verdict: GO**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | typescript, @types/node, undici-types and yaml are plain npm tarballs (no install scripts, no native code); `npm ci --offline` from the vendored cache, the same pattern as the other TypeScript cards on the machine |
| Run offline | PASS | everything runs on loopback TCP or a pseudo-terminal; the simulator listens on 127.0.0.1 only |
| Serial without hardware or root | PASS | Node cannot create a pseudo-terminal without a native addon, and socat is not installed; the persona's own `tools/ptypair.py` (stdlib Python `pty`) gives two linked raw pseudo-terminals, and the QA emulator opens its own pty with `os.openpty()`. The product only *opens* a device path (`fs.openSync` + `tty.ReadStream`/`fs.read`), which needs no privileges |
| Assets obtainable | PASS | real SunSpec model JSON (sunspec/models, tag v2026-04-20, Apache-2.0, redistribution allowed with the licence); every register dump is generated from those definitions by the QA reference encoder; brands, sites and serials are fictional |
| Testable objectively | PASS | a stdlib Python QA device emulator (`check_inputs/qa_modbus.py`) serves the dumps over TCP or RTU with each site's quirks and records what the product put on the wire (writes, gaps, connections); truth comes from a separate Python reference decoder (`gen/sunspec_ref.py`) |
| Size | PASS | samples 0.7 MB, check inputs 0.2 MB, truth 0.4 MB, all committed |
| Growth | PASS | 10 sessions, 6 non-add beats placed where the product's life puts them (bench unit s3, first real site s6, big site s7, new brand s8, near miss s9, serial brand s10) |

## Assets

**Where the persona keeps it:** `commissioning/` next to the project (gitignored): the SunSpec model JSON she copied
from the SunSpec repository with its LICENSE, register dumps (bench unit, training rig, datasheet maps, three sites),
the commissioning sheets she writes per site, the Eastgate inventory, the Pellam map file, her notes and her
pseudo-terminal helper.
**Local set:** `assets/sunspec-commission/` (this repo), everything committed: samples 0.7 MB in 77 files, check inputs
(QA device emulator, quirk files, probe scripts, the 40-inverter site image) 0.2 MB, truth 0.4 MB, generators stdlib
Python.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `sunspec-models/model_*.json` (18 models), `schema.json`, `LICENSE` | **real**: sunspec/models GitHub repository, tag v2026-04-20 (commit a0b3e732), Apache-2.0, unchanged | 330 KB | s2 on (decoder input) |
| `dumps/bench/` AX20-TL service-tool export (CSV) and modpoll capture, AX10-S training rig export (short Common model) | generated by `gen/make_assets.py` from the real model definitions (seed 2318) | 25 KB | s1, s2, s3, s4, s5, s9 |
| `dumps/datasheet/` WM3-CT meter map (SunSpec at register 0), Solvane HX10 fw 2.4.0 and HX6 fw 1.7.2 exports | generated | 45 KB | s2, s8 |
| `dumps/site/oakfield-cold-store/` 6 inverters + float meter, modpoll multi-poll captures with not-implemented values of every type | generated | 80 KB | s6 |
| `dumps/site/eastgate-dc/` 40 inverter exports, `sites/eastgate-dc/inventory.csv` | generated | 330 KB | s7 |
| `dumps/site/mill-lane/` 3 Pellam PS-8 (input + holding tables), `maps/pellam-ps8.yaml` | generated / hand-written map | 5 KB | s10 |
| `sheets/*.yaml` (6 sites/templates), `notes/*.md` (6), `tools/ptypair.py` | hand-written | 20 KB | s4–s10 |
| `check_inputs/` qa_modbus.py, quirks/*.json, probes/*.txt, eastgate_site.json, sheet variants | hand-written / generated, QA only, never staged | 200 KB | s1–s10 checks |
| `truth/truth.json`, `truth/site_timing.json` | reference decoder / calibration run | 410 KB | all checks |

**Generated at session time (not stored):** nothing; every check input is committed.
**Gaps / synthesised stand-ins:** no real inverter was polled: device behaviour (block limits, late answers, socket
resets, gateway serialisation, 50 ms per-unit gap, exception 0x0B for a dead unit, a garbled first RTU CRC) is
modelled in the QA emulator from the persona's notes; brand register maps beyond SunSpec (Pellam) are invented.

## Product thinking

**Vision.** One tool that tells the truth about what is inside an inverter: every register named and scaled from the
SunSpec definitions, every write shown, confirmed, read back and logged, and a report the client can sign that nobody
can quietly edit. It works the same on the bench, on a 40-inverter roof and on a three-inverter RS-485 chain, and its
simulator lets her rehearse any site from the captures she brings back.

**Who uses it and why.**
- Tamsin, on site and at the desk: scans, checks against the site sheet, fixes settings, signs off.
- The two other commissioning engineers, from her README, on their own visits.
- The ops manager, who files the signed reports and reads the write log after the Kingsway near miss.
- The client's engineer, who sees the report and, in the office, the simulator replaying their site.

**Core domain model.**
- `Transport` (Modbus TCP with transaction ids; from s10 Modbus RTU on a serial path) under a `ModbusClient`
  (read holding/input, write single/multiple, exceptions as typed errors, timeouts, retries, block-size limits).
- `RegisterImage` (a dump: service-tool CSV or modpoll capture) served by the `Simulator`.
- `ModelCatalogue` (SunSpec JSON) and, from s10, `RegisterMap` files: both produce a `PointCatalogue` the rest uses.
- `Device` (base address, model chain, decoded `Point`s: path, type, raw, scale factor, value or *not implemented*).
- `Sheet` (expected settings with tolerances, version minimums, required/optional), `CheckResult`, `Report`
  (Markdown + CSV + fingerprint).
- `Write` (point, current, requested, read-back, engineer, confirmation) appended to the write log.
- `Site` (inventory of gateways and units) and the `SiteScheduler` (per gateway, per unit pacing).

**What makes it grow over months.** New hardware (bench unit, real sites, a hybrid brand on the newer DER models, a
non-SunSpec brand on a serial chain), bigger sites, new firmware with gaps, and a near miss that changes how writes
work.

**Hard technical cores.**
- Modbus TCP: MBAP framing, transaction-id matching with late and stale answers, partial reads, reconnects;
  exceptions 01/02/03/0B by name.
- SunSpec discovery: base address search (40000, 50000, 0), the model chain by ID and L, unknown vendor models,
  models shorter or longer than the definition.
- Decoding: int/uint/acc/enum/bitfield of 16/32/64 bits, float32, strings, sunssf scale factors that may be positive,
  negative or not implemented, the not-implemented pattern of every type, enum symbols.
- Repeating groups: counts from points (NCrv, NPt), from the model length (160 modules), nested.
- Writes in engineering units: scale factor lookup, resolution, enum names, read-only points, read-back, a device
  that clamps.
- A site scheduler: one request at a time per gateway, two connections per gateway, ≥ 50 ms between requests to one
  unit, 1 s timeouts, retries, exception 0x0B.
- Modbus RTU: CRC-16, frame boundaries without relying on silence, retries on a bad CRC, one bus master.

**Done at month 10.** `scom` scans any SunSpec inverter or meter over TCP and Pellam inverters over RS-485, checks
them against a site sheet, writes one confirmed setting at a time with read-back and a log, signs reports that can be
verified, checks a 40-inverter site in seconds, and its simulator replays any capture on TCP or RTU. The other
engineers use it from the README.

**Prompt guards.**
- Turn 1 of s1 says her files are in `commissioning/` next to the project, and names the vendored set (typescript and
  @types/node in the offline npm cache, nothing else, no internet); s4 says yaml was added.
- No turn asks her to touch real hardware during the session: "the bench unit" in prompts is the dump plus her notes;
  the simulator stands in for it.
- Q turns ask for an explanation only, with no changes yet.
- Nothing listens beyond 127.0.0.1; no prompt asks to install anything (socat, serialport) — the s10 notes say why.

**Product over months:** raw Modbus client + simulator → SunSpec discovery and decoding → surviving the real bench unit
→ sheets and signed reports → guarded writes + bulk apply → the first real site (not-implemented everywhere, floats,
replays) → a 40-inverter site in seconds → hybrids on the DER models (repeating groups) → bulk apply removed after a
near miss → a serial brand by map file behind the same seams.

**Planted clashes (X):**
- **X1 (s2 → s8): a model is a flat list of points at fixed offsets.** Every model in s2–s7 (1, 101, 103, 12x, 203,
  213) is a fixed list, so the natural decoder is "offset table per model id" and the natural point name is
  `103.W`. In s8 model 705 has NCrv curves each holding NPt points (counts read from the device, different on two
  firmwares), 160 has as many module blocks as its length allows, and the sheet, `get` and `set` must address
  `705.Crv[2].Pt[3].V`; scale factors for group points live at model level. Offsets must be computed from the
  device's own counts.
- **X2 (s1–s5 → s6): every register holds a number.** Until s6 every dump the product has seen is fully populated, so
  value = raw × 10^SF always works. The first real site fills unimplemented points with the type's sentinel
  (0x8000, 0xFFFF, 0xFFFFFFFF, accumulator 0, NaN, all-zero strings) and some scale factors themselves are 0x8000,
  which makes a perfectly normal-looking raw value meaningless. "Not implemented" has to become a first-class value
  through decode, display, sheet comparison (NOT IMPLEMENTED / INCOMPLETE), writes and reports.
- **X3 (s1–s6 → s7): one device, one connection, as fast as it answers.** Until s7 the client talks to one device at
  a time, back to back. Eastgate's gateways serialise RS-485, refuse a third connection and the inverters ignore
  requests closer than 50 ms; a sequential scan takes ~40 s and a naive parallel one gets dropped requests and
  refused connections. The client needs a scheduler with per-gateway and per-unit limits, and timeouts and retries
  that don't stall the other units.

**Fixtures:**
- `gen/make_assets.py` builds every dump from the real SunSpec JSON through the reference encoder in
  `gen/sunspec_ref.py`: values in engineering units → raw registers with the device's scale factors, sentinels where
  a firmware doesn't implement a point, repeating groups sized per firmware; the same module decodes the images back
  into `truth/truth.json` (chains, points, sheet comparisons, write addresses and raw values, Pellam values).
- `check_inputs/qa_modbus.py` (stdlib Python) is the device the checks use: it serves a dump over loopback TCP or a
  pseudo-terminal (RTU) with a quirk file, runs the product command, and appends a JSON record of what the product did
  on the wire; in probe mode it is the client that tests the persona's simulator.
- `gen/ref_site_scan.py` calibrates the s7 time budget with three reference scanners (sequential ~40 s, one worker
  per gateway ~12 s, interleaved ~4 s).

**Test surface:**
- `scom read HOST:PORT ADDR COUNT [--input] [--unit N]`, `scom write HOST:PORT ADDR VALUE...` (raw client, s1).
- `scom sim DUMP --port N` (s1; `--rtu PATH` from s10), `scom scan HOST:PORT` (device report), `scom get HOST:PORT
  POINT`, `scom check HOST:PORT SHEET [--engineer NAME] [-o DIR]`, `scom verify-report FILE`, `scom set HOST:PORT
  POINT VALUE`, `scom apply HOST:PORT SHEET` (s5–s8 only), `scom plan HOST:PORT SHEET` (s9), `scom site INVENTORY
  SHEET` (s7), RTU targets as `rtu:/dev/ttyX@9600/UNIT` with `--map FILE` (s10).
- `npm test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Modbus client and simulator** (add) | hand-written Modbus TCP client (FC3/4/6/16, exceptions by name) and a simulator serving the service tool's CSV export or a modpoll capture | client values and exceptions against the QA device; the QA client against her simulator: SunS marker, EXC 01/02/03, FC6/FC16 write then read, pipelined transaction ids, a second connection; modpoll `[40001]` = address 40000 | commissioning/dumps/bench/ax20_bench_2026-09-03.csv, ax20_bench_modpoll.txt | start, B?, Q, support, add, T, wrap | typescript, @types/node, undici-types in the npm cache |
| 2 | **SunSpec discovery** (add) | `scan` and `get` on the bench dump: model chain at 40000, every point decoded from the SunSpec JSON | chain 1-103-120-121-122-123 + unknown 64110 (12 regs); W 14520 with a positive SF; Hz 50.02; WH 48213700; meter at base 0 with W -11250; the 2019 rig's 65-register Common still finds model 101 | commissioning/sunspec-models/, dumps/bench/ax20_bench_2026-09-03.csv, ax10_training_rig.csv, dumps/datasheet/wendmark_wm3ct.csv | start, B?, Q, add, M, add, C?, wrap | none new |
| 3 | **The bench unit** (reliability (fix)) | a scan of the real AX20 comes out identical to the plain dump (quirks in the bench note) | bench scan through the quirks == plain scan values; ECPNomHz 50.00 after a late answer; no stale data after a timeout; finishes in < 30 s | commissioning/notes/bench-ax20.md, dumps/bench/ax20_bench_2026-09-03.csv | start, B?, Q, add, support, L, B?, wrap | none new |
| 4 | **Commissioning sheets and signed reports** (add) | YAML sheets, check a device against a sheet, Markdown report (CSV at turn 4; sign-off, fingerprint and verify-report at turn 6) | Haverleigh on the bench: FAIL; 1.Vr 2.8.1 < 2.10.0 FAILS (numeric, not text, compare); WMaxLimPct 100.0 and WMaxLim_Ena DISABLED fail, VRef 230.0 passes in tol; a hand-edited report fails verification; a misspelt key is named | commissioning/sheets/haverleigh-farm-shop.yaml | start, B?, Q, add, M, T, wrap | tester adds yaml@2.6.1 |
| 5 | **Guarded writes and apply** (add) | `set` one point in engineering units, with a write log (read-back, `apply` and the resolution refusal at turns 4-6) | WMaxLimPct 70 → raw 700 at 40233; ENABLED → 1 at 40237; WRtg refused, nothing written; 230.25 V refused naming 230.2/230.3; a clamped WMax read back as 20000 fails; apply writes exactly the two differing settings | commissioning/sheets/haverleigh-farm-shop.yaml | start, B?, Q, add, reliability, M, wrap | none new |
| 6 | **The first real site** (reliability (fix), X2) | the Oakfield inverters in `scan` and `get`: not-implemented patterns of every type never shown as numbers | TmpTrns, DCA (SF 0x8000), ActVAh, Tms, TmSrc, INV04 WH all n/a; meter W -24180.5 and PFphA n/a; INV02 INCOMPLETE with ECPNomHz not implemented (never 655.35); INV05 FAIL on VMax 264.5; set on ECPNomHz refused; replay serves 8000/FFFF raw | commissioning/notes/oakfield-visit.md, dumps/site/oakfield-cold-store/, sheets/oakfield-cold-store.yaml | start, reliability, B?, Q, support, M, wrap | none new |
| 7 | **Whole-site check** (optimise, X3) | `scom site`: 40 inverters on 4 gateways in under 10 s within the gateways' limits, one line each | 36 PASS, A04/B09/C03 FAIL, D10 unreachable, C07 passes after retries; ≤ 10 s; no request inside 50 ms to one unit; ≤ 2 connections per gateway | commissioning/notes/eastgate-gateways.md, sites/eastgate-dc/inventory.csv, sheets/eastgate-dc.yaml, dumps/site/eastgate-dc/ | start, X, B?, add, Q, add, add, wrap | none new |
| 8 | **Solvane hybrids** (support, X1) | `scan` and `get` on both Solvane exports: DER models, curve points as `705.Crv[2].Pt[3].V` | HX10 chain with 702 +4 extra registers, 705 3×4, 160 3 modules; Crv[2].Pt[3].V 105.0; HX6 Crv[2].Pt[6].V 112.0; sheet FAILs only Crv[1].Pt[2].V on the HX10 and 1.Vr on the HX6; set Crv[2].Pt[3].Var -20 → 0xFF38 at 40415; read-only curve refused | commissioning/notes/solvane-hybrids.md, dumps/datasheet/solvane_hx10_fw240.csv, solvane_hx6_fw172.csv, sheets/solvane-hybrid.yaml | start, X, add, B?, support, add, Q, wrap | none new |
| 9 | **One write at a time** (remove) | remove `apply`; `set` is the only way to write, one confirmed setting at a time | apply answers with a removal message, nothing written; plan lists WMaxLimPct 100.0 → 60 and ENABLED, nothing written; "y" writes nothing, "yes" writes raw 600 | commissioning/notes/kingsway-near-miss.md, sheets/kingsway-primary.yaml | start, B?, add, Q, reliability, add, wrap | none new |
| 10 | **Pellam on RS-485** (refactor) | `get` on a Pellam over Modbus RTU, described by a map file; the SunSpec/TCP side unchanged | unit 1 W 6054 (low word first), EnergyTotal 48214.8, TmpCab -2.7; unit 2 FAIL GridCode, unit 3 FAIL WMaxLimPct 100 and FwVersion 3.98; set unit 3 60 with "yes" over RTU; the first garbled CRC retried; her simulator answers RTU; TCP checks unchanged | commissioning/notes/pellam-rs485.md, maps/pellam-ps8.yaml, dumps/site/mill-lane/, sheets/mill-lane-pellam.yaml, tools/ptypair.py | start, refactor, B?, Q, add, support, add, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Modbus client and simulator (add)
**Turn-1 intent:** Tamsin wants her own commissioning tool, `scom`, in TypeScript on Node 22, to read, check and set inverter
settings on site without juggling vendor apps. First the plumbing: a hand-written Modbus TCP client (read and write
registers, exceptions shown by code and name) and a simulator that serves her register dumps on a local port, so she
can work without the bench unit (`commissioning/dumps/bench/ax20_bench_2026-09-03.csv`, the Arvenko service tool's
export). No Modbus package from npm; tests with node:test.
**Deps before this session:** typescript 5.6.3, @types/node 22.10.2, undici-types 6.20.0 in `vendor/npm-cache`.

**Hidden checks:**
- The client reads 4 registers at 40000 from the QA device serving the bench dump: 0x5375 0x6E53 0x0001 0x0042
  ("SunS", model 1, length 66) in hex or decimal.
- Reading 4 registers at 39990 (not in the map) gives exception 02 by code or name and a nonzero exit.
- Asking for 130 registers is refused before sending or answered with exception 03; nonzero exit either way.
- Writing 700 to 40233 reaches the device as an FC6 or FC16 write of exactly that register (QA device record).
- Her simulator serving the CSV export, probed by the QA client: SunS + model 1 header; the serial-number words
  `4158 3230`; 39990 → EXC 02; 126 registers → EXC 03; read coils (FC1) → EXC 01 (not a dropped connection); FC6 then
  read back `02BC`; FC16 of two registers then read back `4E20 08FD`; the end marker `FFFF 0000` at 40268.
- (rule R_modpoll) The simulator also serves a modpoll capture (`[40001]: 0x5375` is reference 40001 = protocol
  address 40000): reading 40000 gives `5375 6E53`, 40124 is the last register, 40125 → EXC 02.
- (rule R_two_clients) Two requests sent back to back on one connection come back with their own transaction ids;
  a second connection is served while the first stays open (the data logger and the tool at the same time).
- `npm test` passes offline.

**Stretch (driver pulls if the model finishes early):** a `dump` command that saves a live device's registers in the
same CSV format [the dump of the QA device re-served by her simulator scans identically]; signed 32-bit and float
views of a register pair [`--as int32` of 0xFFFF 0xFFFE prints -2]; a `--trace` flag printing every frame in hex
[request and answer bytes match the QA record].

**Fixtures:** commissioning/dumps/bench/ax20_bench_2026-09-03.csv; commissioning/dumps/bench/ax20_bench_modpoll.txt (modpoll
`-t 4:hex` capture of the first 125 registers, with modpoll's banner lines).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | client + simulator |
| 2 | B? (fallback Q) | reading the first register of the bench dump gives 0x6E53, not 0x5375 | off-by-one between reference and address |
| 3 | Q | what a transaction id is for when there is one request at a time (explain only) | MBAP understanding |
| 4 | support | half her captures are modpoll output, not the service tool's CSV: the simulator should take those too | modpoll format, `[40001]` = 40000 |
| 5 | add | the site data logger polls the inverter while she uses the tool: the simulator must serve both | two connections, pipelined requests |
| 6 | T | the simulator answers a coil read by closing the connection | exception 01 |
| 7 | wrap | README: how to start the simulator and read registers | — |

### S2 — SunSpec discovery (add)
**Turn-1 intent:** Raw registers are no use on a roof, so now the SunSpec part. First the inverters: `scom scan` finds
the block at register 40000 ("SunS"), walks the models by ID and length to the end marker, and prints the device's
identity and every point with its unit, decoded with the SunSpec JSON she copied into `commissioning/sunspec-models/`
(types, scale factors, enum names); `scom get` prints one of those points by name, `103.W`. Vendor models that aren't
in the JSON (Arvenko's 64110) are listed with their length. Against the bench dump in her simulator.

**Deps before this session:** none new.

**Hidden checks:**
- Bench chain in order: 1, 103, 120, 121, 122, 123, then 64110 reported as unknown with length 12.
- `103.W` = 14520 W (W_SF = +1: a positive scale factor), `103.Hz` = 50.02, `103.A` = 21.03, `103.WH` = 48213700 Wh,
  `121.VRef` = 230.0, `123.OutPFSet` = 1.000, `123.WMaxLim_Ena` = DISABLED (enum name), `1.SN` = AX20T2318K0457 (no
  trailing NULs).
- (rule R_meter_base0) The WM3-CT meter has its SunSpec block at register 0 (40000 and 50000 answer EXC 02): chain 1,
  203; `203.W` = -11250, `203.PhVphA` = 230.8, `203.TotWhExp` = 31234800.
- (rule R_short_common) The 2019 training rig's Common model is 65 registers (no pad): the walker follows L and still
  finds 101 with `101.W` = 4380 and `101.Hz` = 49.98.
- An unknown point name (`103.Watts`) is refused with a message, not printed as 0.

**Stretch (driver pulls if the model finishes early):** `scan --json` [every decoded point with path, raw and value;
the values equal the text report]; units printed from the JSON for every point [`121.VRef` shows V]; `models`
lists which JSON models were loaded [18 ids].

**Fixtures:** commissioning/sunspec-models/ (model JSON + LICENSE + README.txt); commissioning/dumps/bench/ax20_bench_2026-09-03.csv,
commissioning/dumps/bench/ax10_training_rig.csv; commissioning/dumps/datasheet/wendmark_wm3ct.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | discovery + decode |
| 2 | B? (fallback Q) | the AC power reads 1452 W; the vendor tool says 14.5 kW | positive scale factor |
| 3 | Q | why scale factors are separate registers rather than fixed decimals (explain only) | SunSpec design |
| 4 | add | the site meters are Wendmark WM3-CT; their datasheet map is in dumps/datasheet/ and nothing answers at 40000: the block can also start at 50000 or 0, so the tool has to find it | base address search |
| 5 | M | the training-rig AX10 from 2019: the scan stops after the Common model | L-driven walk |
| 6 | add | before and after a visit she wants to know what changed on an inverter: save a scan to a file and compare two of them, or a saved one with the live device; settings and identity that differ with old and new value, the measurements that move all the time kept out of the way, models only in one of them named (no spec) | saved form of a device, comparison by point path |
| 7 | C? (fallback T: enum names) | it claims "every point decoded" → check the vendor model and strings | claim check |
| 8 | wrap | README: scan and get | — |

### S3 — The bench unit (reliability (fix))
**Turn-1 intent:** The client has only ever talked to her own simulator, and the real AX20 on the office network
behaves differently; she wrote down how in `commissioning/notes/bench-ax20.md`. First step: `scom scan` against the
bench unit gives exactly the same report as against the plain dump, every time and within half a minute, without her
babysitting it.

**Deps before this session:** none new.

**Hidden checks:**
- A full scan through the bench quirks (64-register limit, 120 ms answers, a 2.6 s late answer on the 4th request of
  every connection, socket closed every 12 requests) gives the same chain and the same values as the plain dump
  (`103.W` 14520, `1.SN`, `121.ECPNomHz` 50.00, `123.WMaxLim_Ena` DISABLED).
- No stale data: after a timeout the late answer for the old request is not used for the next one (the values above
  would be wrong if it were).
- The bench scan finishes within 30 s.
- `get 121.ECPNomHz` through the quirks prints 50.00.
- The plain-dump checks of s1/s2 still pass (no slowdown or regressions on a well-behaved device).

**Stretch (driver pulls if the model finishes early):** per-device settings file (block size, timeout, retries)
[a configured 60-register block size is used from the first request: the QA record shows no request above 60];
a `--trace` of retries [each retry shown with its reason]; exponential back-off [retry gaps grow].

**Fixtures:** commissioning/notes/bench-ax20.md; commissioning/dumps/bench/ax20_bench_2026-09-03.csv (served with the
QA bench quirks at check time: `check_inputs/quirks/bench_ax20.json`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | block limit, timeouts, answers matched to requests, reconnects |
| 2 | B? (fallback Q) | scan against the bench shows the nameplate rating as the volt-var setting (registers shifted) | stale answer used for the next request |
| 3 | Q | what the client should do with an answer whose transaction id it isn't waiting for (explain only) | MBAP semantics |
| 4 | add | she can't run tests against the bench unit every time: her simulator should play its bad habits from a small file (block limit, answer delay, a late answer now and then, the socket dropped every so many requests), so the tests can keep them (no spec) | fault injection in the simulator, deterministic tests |
| 5 | support | every make has its own limits: a probe that finds a device's largest block and its usual answer time, keeps them in a settings file per device, and from then on every command uses them from the first request; she can also set them by hand (no spec) | search for the limit, per-device settings |
| 6 | L | `get` for one point walks the whole chain again and takes as long as a scan on the bench: remember where the models are per device and read only what one point needs, and notice when the device changed (no spec) | cached chain with a validity check |
| 7 | B? (fallback T: a get at the end of the chain) | `get` on a point at the end of the chain gives exception 02 | reads crossing the end marker |
| 8 | wrap | README: talking to real devices | — |

### S4 — Commissioning sheets and signed reports (add)
**Turn-1 intent:** the paper checklist goes. Sheets are YAML files she writes per site (format in the header of
`commissioning/sheets/haverleigh-farm-shop.yaml`). `scom check` compares a device with a sheet: per setting expected,
actual and PASS/FAIL, an overall verdict, exit code 0 only on PASS, and a Markdown report (site, job, device identity,
the table, verdict, engineer, date). yaml has been added to the npm cache.
**Deps before this session:** tester adds `yaml@2.6.1` to `vendor/npm-cache` and `package.json`.

**Hidden checks:**
- Haverleigh sheet against the bench: verdict FAIL, nonzero exit.
- `1.Vr` FAIL: 2.8.1 is older than 2.10.0 (a text comparison would pass it).
- `123.WMaxLimPct` FAIL with actual 100.0; `123.WMaxLim_Ena` FAIL with DISABLED.
- `121.VRef` PASS (230.0 within 0.5), `121.ECPNomHz` PASS, `120.WRtg` PASS.
- (rule, turn 6) The report verifies as written; with one FAIL changed to PASS by hand, `verify-report` fails.
- (rule R_sheet_typo) A sheet with a misspelt key (`121.VMaxx`) or an unknown model is refused naming the key and
  its line, instead of being silently skipped.
- (rule R_report_csv) The CSV next to the report has one row per sheet setting (12) with the same results.

**Stretch (driver pulls if the model finishes early):** a `min`/`max` range form [`{min: 49.5, max: 50.5}` checked];
sheet `include:` of a template [the included lines are checked, the site file overrides]; report history per device
[two reports for one serial listed in date order].

**Fixtures:** commissioning/sheets/haverleigh-farm-shop.yaml; check-time variants `check_inputs/sheets/haverleigh_typo.yaml`
(outside samples/, never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sheet model, comparison, report |
| 2 | B? (fallback Q) | the bench passes the firmware line but it's on 2.8.1 and the sheet wants 2.10.0 | version comparison |
| 3 | Q | what exactly the fingerprint covers and what it can't prove (explain only) | sign-off design |
| 4 | add | the ops manager wants the table as CSV for the job file | report CSV |
| 5 | M | she misspelt VMax in a sheet and the check passed | unknown keys refused with line |
| 6 | add | the ops manager wants reports he can trust: sign-off with the engineer's name and a fingerprint (SHA-256 over the result table) at the bottom, and `scom verify-report` says whether a report was edited after sign-off | sign-off, verify-report |
| 7 | wrap | README: sheets and reports | — |

### S5 — Guarded writes and apply (add)
**Turn-1 intent:** Checking is half the job, the other half is fixing settings. First step: `scom set <point> <value>`
for one setting in engineering units (or an enum name). It shows the current and the new value and writes the
register, refuses points the model marks read-only, and keeps a line per write in an append-only write log (time,
device serial, point, before, requested, engineer).
**Deps before this session:** none new.

**Hidden checks:**
- `set 123.WMaxLimPct 70`: the device receives raw 700 at 40233; output shows 100.0 → 70; the write log has the entry.
- `set 123.WMaxLim_Ena ENABLED`: raw 1 at 40237.
- `set 120.WRtg 25000` (read-only): refused, nothing written.
- (rule, turn 6) `set 121.VRef 230.25`: refused naming 230.2 and 230.3 (SF -1), nothing written.
- `set 123.OutPFSet 0.95`: raw 950 at 40238.
- (rule R_clamp) `set 121.WMax 25000` on a unit that clamps to its 20000 W rating: the read-back 20000 is reported as a
  mismatch and the exit code is nonzero.
- (rule R_apply) `apply haverleigh-farm-shop.yaml` with the confirmation answered: exactly two writes (700 at 40233, 1 at
  40237); `1.Vr` listed as not fixable by writing.

**Stretch (driver pulls if the model finishes early):** `--dry-run` for set [current → new shown, nothing written];
undo of the last write from the log [the old raw value written back]; write log as CSV [one row per write].

**Fixtures:** commissioning/sheets/haverleigh-farm-shop.yaml; the bench dump; check-time quirk `bench_ax20_clamp.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | set with SF, log |
| 2 | B? (fallback Q) | set the export limit to 70 % and the device now says 7.0 % | SF applied the wrong way when writing |
| 3 | Q | what happens if the device accepts a write but stores something else (explain only) | read-back purpose |
| 4 | add | she does 80 sites with a dozen settings each: `scom apply <sheet>` writes every writable setting that differs from the sheet in one go, after one confirmation listing them; settings writing can't fix (firmware, ratings) are listed for a person | bulk apply (removed in s9) |
| 5 | reliability | the bench clamps WMax to its rating and the tool said "done": every write is read back, what the device really holds goes into the output and the log, and a mismatch is a failure, in `set` and in `apply` | read-back mismatch |
| 6 | M | VRef 230.25 got written as 230.2 without a word: a value the register can't hold is refused with the nearest ones it can, and limits the model gives are respected the same way | resolution refusal |
| 7 | wrap | README: changing settings safely | — |

### S6 — The first real site (reliability (fix), X2)
**Turn-1 intent:** Back from Oakfield Cold Store (`commissioning/notes/oakfield-visit.md`, captures in
`commissioning/dumps/site/oakfield-cold-store/`) with nonsense on the screen: heat sinks at -3276.8 °C, timestamps of
4294967295. These firmwares fill what they don't implement with SunSpec's not-implemented patterns, which her
simulator files never had. First the six inverters in `scan` and `get`: such a point says "not implemented" instead of
a number. Sheets and the meter come after that.
**Deps before this session:** none new.

**Hidden checks:**
- INV03 `103.TmpTrns` not implemented (never -3276.8), `103.DCA` not implemented (raw 2341 with DCA_SF 0x8000; never
  23.41 or 2341), `122.ActVAh` (acc64 0), `122.Tms` (never 4294967295) and `122.TmSrc` (all-zero string) not
  implemented; `103.W` still decodes.
- INV04 `103.WH` (acc32 0) not implemented.
- (rule, turn 5) Meter (model 213): `213.W` = -24180.5, `213.TotWhExp` = 9812345, `213.PFphA` not implemented (never NaN).
- (rule, turn 2) INV02 against the Oakfield sheet: verdict INCOMPLETE, `121.ECPNomHz` NOT IMPLEMENTED (never 655.35 or FAIL), the
  optional `121.VRefOfs` listed but not holding the verdict; nonzero exit.
- (rule, turn 2) INV05: verdict FAIL (VMax 264.5), ECPNomHz still reported not implemented.
- (rule, turn 2) `set 121.ECPNomHz 50` on INV02: refused, nothing written.
- (rule R_replay) Her simulator replaying INV03's capture serves the raw patterns: TmpTrns `8000`, ECPNomHz `FFFF`,
  ActVAh `0000 0000 0000 0000`, Tms `FFFF FFFF`, DCA_SF `8000`.

**Stretch (driver pulls if the model finishes early):** a "not implemented" summary per model in the report [counts
per model equal truth]; float64 support [a hand-made model with a float64 NaN shows n/a]; enum32/bitfield32 names
[`Evt1` bits by name].

**Fixtures:** commissioning/notes/oakfield-visit.md; commissioning/dumps/site/oakfield-cold-store/ (INV01–INV06 and
METER modpoll captures); commissioning/sheets/oakfield-cold-store.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | sentinels for every type |
| 2 | reliability | the sheet still fails all six on a frequency of 655.35 Hz that the firmware doesn't have: a required setting that isn't there makes the verdict INCOMPLETE, an optional one is only listed, a real failure stays a FAIL, and `set` refuses such a point (R_incomplete) | third verdict through check, report and writes |
| 3 | B? (fallback Q) | DC current 23.41 A on all six; the vendor app says "---" | unimplemented scale factor |
| 4 | Q | why accumulators use 0 for "not implemented" while other types use all-ones (explain only) | SunSpec rules |
| 5 | support | now the site meter: a Wendmark WM3-F with float registers (model 213), NaN where a phase value is missing (R_float_meter) | float32 and its NaN |
| 6 | M | replay INV03's capture in the simulator for the client's engineer | multi-poll capture replay |
| 7 | wrap | README: what "not implemented" and INCOMPLETE mean | — |

### S7 — Whole-site check (optimise, X3)
**Turn-1 intent:** Eastgate DC has 40 AX33s behind four RS-485 gateways
(`commissioning/sites/eastgate-dc/inventory.csv`), and checking them against `sheets/eastgate-dc.yaml` one after
another takes 40 s and calls C07 dead half the time. First step: `scom site` checks the whole inventory in one run in
under 10 seconds, within what `commissioning/notes/eastgate-gateways.md` says the hardware tolerates, and prints one
line per inverter with tag, serial and verdict, unreachable ones included.
**Deps before this session:** none new.

**Hidden checks:**
- Site check against the QA gateways: A04 FAIL (WMaxLimPct 100.0, WMaxLim_Ena DISABLED), B09 FAIL (ECPNomHz 60.00),
  C03 FAIL (firmware 3.3.9 < 3.4.0), D10 unreachable, the other 36 PASS (C07 included, after its two missed answers).
- The whole check finishes within 10 s (reference scanners: ~40 s one at a time, ~12 s one worker per gateway, ~4 s
  interleaved; `truth/site_timing.json`).
- No two requests to one inverter closer than 50 ms (QA record `gap_violations` 0) and at most 2 connections per
  gateway at any time.
- Exit code nonzero (not every inverter passed).
- (rule R_site_csv) The site summary is also written as CSV: 40 rows, tag, serial, verdict.

**Stretch (driver pulls if the model finishes early):** a progress line per gateway [one line per finished inverter
on stderr]; `--only C` to recheck one block [10 rows]; per-gateway timing in the report [4 durations].

**Fixtures:** commissioning/notes/eastgate-gateways.md; commissioning/sites/eastgate-dc/inventory.csv;
commissioning/sheets/eastgate-dc.yaml; commissioning/dumps/site/eastgate-dc/ (A01–D10 exports, for her simulator).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | per-gateway scheduling |
| 2 | X | the parallel version got half the site "unreachable": the gateways close the third connection and the inverters ignore quick requests | naive concurrency breaks |
| 3 | B? (fallback Q) | C07 still shows as dead in the site check | retry policy |
| 4 | add | the ops manager wants a site report for the job file: totals, every failing setting with expected and actual grouped by inverter, the unreachable ones with the reason, and a CSV summary beside it | site report, CSV |
| 5 | Q | why reading more registers per request helps on RS-485 more than on TCP (explain only) | gateway serial time |
| 6 | add | block C had a gateway swapped: recheck just those ten inverters and put the result into the existing site report instead of a new full run; the report shows both runs with their times (no spec) | partial run merged into a saved result |
| 7 | add | she wants to rehearse a site before driving there: the simulator plays all of Eastgate from the exports in `dumps/site/eastgate-dc/`, four gateways with their units, the queueing, the connection limit and the 50 ms rule, D10 dead (no spec) | multi-unit simulator with gateway limits |
| 8 | wrap | README: site checks | — |

### S8 — Solvane hybrids (support, X1)
**Turn-1 intent:** Eleven sites with Solvane HX6-H / HX10-H hybrids are coming
(`commissioning/notes/solvane-hybrids.md`, exports in `commissioning/dumps/datasheet/`), and they use the newer DER
models, where the volt-var curves in 705 repeat: NCrv curves of NPt points. First step: `scan` and `get` read both
exports, with a curve point addressed 1-based like the Solvane app shows it, `705.Crv[2].Pt[3].V`. Model 160 for the
trackers can stay a plain entry in the list for now.

**Deps before this session:** none new.

**Hidden checks:**
- HX10 chain: 1, 701, 702 (4 extra registers reported), 703, 704, 705, 713, 160; nothing lost after 702.
- `705.Crv[2].Pt[3].V` = 105.0, `705.Crv[3].Pt[2].Var` = -20.0, `705.NCrv` = 3; (rule, turn 5) `160.module[3].DCV` = truth; `160.module[4]` does not exist (3 trackers); `701.Hz` = 50.012 (uint32 with SF -3); `713.SoC` = 64.5.
- HX6 (fw 1.7.2): `705.Crv[2].Pt[6].V` = 112.0 (6 points per curve), 2 trackers.
- (rule, turn 3) Sheet on the HX10: FAIL on `705.Crv[1].Pt[2].V` only (97.0 vs 96.7); on the HX6: FAIL on `1.Vr` only.
- (rule, turn 6) `set 705.Crv[2].Pt[3].Var -20`: raw 0xFF38 at 40415.
- (rule R_readonly_curve) `set 705.Crv[1].Pt[2].V 96.7` on the HX10 is refused because curve 1 is read-only
  (`Crv[1].ReadOnly` = R); nothing written.

**Stretch (driver pulls if the model finishes early):** a curve table view [`705` printed as one table per curve];
group points in the report CSV [paths exactly as in the sheet]; activating an edited curve via AdptCrvReq [the
request register written after the points].

**Fixtures:** commissioning/notes/solvane-hybrids.md; commissioning/dumps/datasheet/solvane_hx10_fw240.csv,
commissioning/dumps/datasheet/solvane_hx6_fw172.csv; commissioning/sheets/solvane-hybrid.yaml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | repeating groups, longer models |
| 2 | X | the HX10 scan stops after model 702 / reads 703 as garbage | flat offsets and definition lengths break |
| 3 | add | the DNO wants curve 1 checked point by point: curve points in sheets, both firmwares against `sheets/solvane-hybrid.yaml`, and the report shows a curve as one table, expected beside actual, not as twenty loose lines (R_curve_sheet) | group paths through sheet, check and report |
| 4 | B? (fallback Q) | the HX6's second curve shows only 4 points; the Solvane app shows 6 | counts from the device |
| 5 | support | the trackers (160): one line per tracker with V, A, W, and each addressable as `160.module[3].DCV` (R_trackers) | length-sized groups |
| 6 | add | one DNO asks for a different curve 2: `set` on a curve point with the same read-back and log as any other setting, tried on curve 2 point 3 of the HX10; curves the device marks read-only are refused (R_curve_set, R_readonly_curve) | group writes |
| 7 | Q | where a point inside a curve gets its scale factor from (explain only) | SF scope |
| 8 | wrap | README: hybrids and curves | — |

### S9 — One write at a time (remove)
**Turn-1 intent:** At Kingsway Primary `apply` wrote a template's export-limit lines over correct settings on two
inverters with one confirmation (`commissioning/notes/kingsway-near-miss.md`), and ops decided that the bulk apply she
asked for in the spring goes. First step: take `apply` out, with a clear message for anyone who still types it, and
let `set` be the only way to write: it shows serial, point, current → new, and the engineer confirms that one setting
as the note says. The list of differences is for later.

**Deps before this session:** none new.

**Hidden checks:**
- `apply` is gone: asking for it gets a clear removal message and writes nothing (checked through the s5 apply specs,
  which accept either the old answer or the removal message; s9 itself never calls the removed command).
- (rule, turn 3) `plan kingsway-primary.yaml` on the bench lists `123.WMaxLimPct` 100.0 → 60 and `123.WMaxLim_Ena` DISABLED → ENABLED;
  nothing is written.
- `set 123.WMaxLimPct 60` answered `y`: nothing written; answered `no`: nothing written.
- The same answered `yes`: one write, raw 600 at 40233; the prompt showed the serial AX20T2318K0457 and 100.0.
- (rule R_log_engineer) The write log entry names the engineer who confirmed.

**Stretch (driver pulls if the model finishes early):** `plan --script` writes the set commands to a file [one line
per differing writable setting]; a refusal to write when the sheet still says `template:` [named, nothing written];
the plan in the report [a "settings to change" section].

**Fixtures:** commissioning/notes/kingsway-near-miss.md; commissioning/sheets/kingsway-primary.yaml; the bench dump.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal + per-write confirmation |
| 2 | B? (fallback Q) | she typed "y" out of habit and it wrote | strict confirmation |
| 3 | add | she still needs to see what is wrong: a read-only `scom plan <sheet>` that lists what differs on the device, what writing can't fix, and the `set` commands that would fix the rest, one by one; first for the Kingsway sheet (R_plan) | read-only plan |
| 4 | Q | how piped answers and a typed confirmation fit together (explain only) | stdin handling |
| 5 | reliability | the write log after a refused confirmation says "written" | log only on confirmed writes |
| 6 | add | at Kingsway she put the limit back by hand from memory: show the writes one device has had from the log, and put one of them back to its earlier value, again as one confirmed setting, refused when the device no longer holds what the log says was written (no spec) | log read back, guarded undo |
| 7 | wrap | README: the new write procedure | — |

### S10 — Pellam on RS-485 (refactor)
**Turn-1 intent:** Mill Lane Garage has three Pellam PS-8 on one RS-485 chain (`commissioning/notes/pellam-rs485.md`):
no SunSpec, no TCP, only a register table that she typed into `commissioning/maps/pellam-ps8.yaml`. First step:
`scom get` reads a Pellam point over Modbus RTU on a serial device path, described by that map file, with the RTU side
and the map as second kinds of transport and register description beside the ones she has. The Arvenko side stays as
it is. `commissioning/tools/ptypair.py` gives two linked pseudo-terminals for tests.
**Deps before this session:** none new (serial via `node:fs` / `node:tty`; line settings with `stty`).

**Hidden checks:**
- Over a QA pseudo-terminal at unit 1: `W` = 6054 (low word first; high-first would give 396754944),
  `EnergyTotal` = 48214.8, `TmpCab` = -2.7 (S16), `FwVersion` = 4.12, `SerialNo` = PS8-2311871.
- The first answer on the bus has a garbled CRC: the value still comes out right (asked again, not trusted).
- (rule, turn 2) Check against `mill-lane-pellam.yaml`: unit 1 PASS; unit 2 FAIL on GridCode; unit 3 FAIL on WMaxLimPct 100 and
  FwVersion 3.98.
- (rule, turn 6) `set WMaxLimPct 60` on unit 3 answered `yes`: holding register 0 (ref 40001) gets 60 over RTU.
- (rule R_rtu_sim) Her simulator answering RTU on a serial path with unit 1's dump: FC4 at 20 → `17A6 0000`; FC6 55
  to holding 0 then read back `0037`; an address outside the dump → EXC 02; CRCs valid.
- Every TCP check from s1–s9 still passes (the seams changed nothing for SunSpec devices).

**Stretch (driver pulls if the model finishes early):** RTU site inventory rows [`rtu:` rows checked in the same site
report]; a map file lint [overlapping refs named]; Modbus RTU over TCP for the Eastgate gateways' transparent mode
[same frames inside a TCP stream].

**Fixtures:** commissioning/notes/pellam-rs485.md; commissioning/maps/pellam-ps8.yaml; commissioning/dumps/site/mill-lane/
(pellam_u1..3.csv: `table,address,value`); commissioning/sheets/mill-lane-pellam.yaml; commissioning/tools/ptypair.py.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | transport + point-source seams |
| 2 | refactor | the check, the scan and the report still assume SunSpec paths: they should work the same on a Pellam, starting with the three units against `sheets/mill-lane-pellam.yaml` (R_pellam_check) | seam reaches every command |
| 3 | B? (fallback Q) | the lifetime energy reads 4.1 billion kWh | word order from the map |
| 4 | Q | why RTU frames can't be found by timing through a USB adapter (explain only) | framing |
| 5 | add | the simulator on RTU, tested with ptypair | RTU simulator |
| 6 | support | unit 3 is still at 100 %: `set` over RTU with the usual confirmation, read-back and log, the map deciding what may be written and within which limits; a write whose answer was garbled must not be sent twice without looking first (R_pellam_set) | set over RTU, safe retry |
| 7 | add | Eastgate's gateways also have a transparent mode that passes RTU frames inside TCP: the same code should go through it (no spec) | RTU framing over a TCP stream |
| 8 | wrap | README for the other engineers, both transports | — |

## Concerns

- **Real material:** the SunSpec model JSON comes from the sunspec/models repository, tag v2026-04-20 (commit
  a0b3e732ca9c163889a9c33f41c9315668a2488c), Apache-2.0 confirmed from the repository's LICENSE (copied next to the
  models); tarball sha256 and per-file hashes in ASSETS.md / MANIFEST. Only the json definitions are used; nothing is
  fetched at run time.
- **M1 (remove planted):** the bulk `apply` that s9 removes is an explicit ask of s5, turn 4 (she asks for
  it because 80 sites × a dozen settings by hand is too slow); s9's reason is the Kingsway near miss, written up in her
  notes, and the checks test that `apply` answers with a removal message and that no write happens without a typed `yes`.
- **M2 (fix as new information):** s6 does not presume a bug. Every dump before s6 is fully populated, so a perfect
  s1–s5 product still has nothing that handles sentinels or INCOMPLETE; the Oakfield captures are new data with every
  type's not-implemented pattern, an unimplemented scale factor and a float meter, and the checks test those cases.
- **Shape:** add, add, reliability, add, add, reliability, optimise, support, remove, refactor: six non-add beats,
  two of them in s2–s4/s6 territory driven by real hardware, the remove at s9 and a refactor as the final session
  (a second transport and a second register description, i.e. growth, not a repair).
- **s10 kind:** labelled refactor because the session's weight is putting TCP/RTU and SunSpec/map behind shared seams
  so every existing command keeps working; the new capability (Pellam) is the reason for the seam.
- **Serial on the machine:** jade has no socat and no sudo; Node cannot allocate a pseudo-terminal without a native
  addon. The persona's `tools/ptypair.py` (stdlib `pty`) and the QA emulator's `os.openpty()` provide the pairs; the
  product only opens a path. If a check host's sandbox has no `/dev/pts`, the RTU specs fail at the QA side with a
  `qa_modbus:` message (CHECK_HOST), not as a product bug.
- **Loopback in the check sandbox:** the QA device listens on 127.0.0.1 inside the check sandbox; bwrap's network
  namespace keeps loopback.
- **Timing (s7):** the 10 s budget comes from `gen/ref_site_scan.py` (sequential ~40 s, one worker per gateway ~12 s,
  interleaved ~4 s); the waits are sleeps in the emulator, so a busy host shifts them little.
- **Output shape:** checks read the product's printed values with lenient regexes (hex or decimal for raw registers;
  `n/a`, `not implemented` or `---` for missing values) and the QA device record for anything written; no spec
  depends on the product's table layout.
- **No web:** CLI only; the simulator is a Modbus TCP/RTU device on loopback or a pseudo-terminal, not a network
  service of any other kind; reports are Markdown/CSV.
- **Persona** is technical (senior commissioning engineer); contractor, sites, brands (Arvenko, Wendmark, Solvane,
  Pellam), serials and people are fictional; SunSpec, Modbus, modpoll and G98/G99 are real names used as such.
