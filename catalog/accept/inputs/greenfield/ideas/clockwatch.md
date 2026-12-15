# clockwatch — clock-sync evidence daemon for trading hosts (Go 1.23, bbolt, go test, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#6`, audit v3 verdict PASS) · **Domain:**
trading infrastructure / time sync / operations evidence · **Depth:** 4/5 · **Card id:** `clockwatch`

**Persona:** Eoin Prosser, 36, site reliability engineer at a 40-person proprietary trading firm in London (fictional,
unnamed): eight order gateways and two market-data handlers disciplined by chrony from a GNSS-fed PPS, four back-office
hosts on NTP, and an FPGA team whose hosts run linuxptp. The firm's licensed time-monitoring agent reaches end of
support in June and the vendor has nothing for on-prem installs; its dashboards were the only record of clock offsets.
Compliance's annual review wants a year of evidence per gateway that it stayed within 100 µs of UTC (1 ms for back
office), every excursion explained. Eoin writes the firm's Go tooling (deploy agents, log shippers); he wants a small
daemon that reads the logs the hosts already write and keeps evidence he can query from the command line.

**Why not an existing tool:** chrony and linuxptp write the numbers but keep no history; Prometheus exporters for them
give dashboards and short retention, not per-host evidence with intervals, sources and dated tolerance classes.
Commercial compliance products exist (the one the firm licensed is going away). Our `occtime` reconciles observatory
clocks for occultation timing: similar data, different product (no operator alerting, no evidence store).

## Stack

**Language / toolchain:** Go 1.23 (go.mod `go 1.23`), modules vendored (`go mod vendor`, builds with `-mod=vendor`);
one binary `clockwatch` with subcommands; `go test ./...`.

| Library | Why (one line) | From |
|---|---|---|
| go.etcd.io/bbolt v1.3.11 (+ golang.org/x/sys v0.26.0) | the evidence store (one file, ACID) | s2 |
| github.com/BurntSushi/toml v1.4.0 | alert rules file | s5 |
| stdlib otherwise | bufio/os tailing, net (Unix socket), crypto/sha256 (s10), compress/gzip | s1 |

**Kept hand-written (the measurable core):** the chrony tracking.log parser (with its repeating banner), the ptp4l and
phc2sys syslog parser, the sample model and evidence arithmetic (max divergence, out-of-tolerance intervals, gaps), the
spool tailer with both rotation styles, alert rules, the dated tolerance registry, source traceability, downsampling
that keeps extrema, the hash chain.

**System libraries:** none. **Size:** binary ≈ 12 MB; his captures 5.7 MB committed, 17.6 MB generated.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go on jade; modules vendored |
| Run offline | PASS | log files in, a bbolt file and text/JSON out, a Unix socket |
| Assets obtainable | PASS | synthetic logs in chrony 4.x and linuxptp formats, one seeded generator; its evidence functions are the reference engine |
| Testable objectively | PASS | max divergence, interval bounds, gap bounds, alert times and per-minute extrema are exact from the printed values |
| Size | PASS | 5.7 MB committed; the month and the 200-host load set are generated (17.6 MB) |
| Growth | PASS | batch check → daemon → PTP → rotation case → alerts → traceability → evidence query → scale → a removal → tamper evidence |

## Assets

**Where the persona keeps it:** captures copied off the hosts into a project folder: `spool_*` (one folder per host,
as `/var/log/chrony` looks), `capture_*`, `month_2025-03/`, `load_200hosts/`, `registry/`, `rules/`, `maintenance/`,
`notes/`. **Local set:** `assets/clockwatch/` (this repo).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `registry/tolerance_classes.csv`, `registry/hosts.csv` | gateway 100 µs, backoffice 1 000 µs; 12 chrony hosts | generated, CC0 | 1 KB | s1 |
| `spool_2025-03-03/chrony/<host>/tracking.log` | 12 hosts, 06:00–12:00 at 16 s, chrony's banner every 32 lines; an excursion, a single spike, a back-office excursion, a 29-minute gap, a GNSS-to-NTP source switch | generated | 2.3 MB | s1, s5, s6 |
| `spool_2025-03-04/chrony/<host>/tracking.log{.1,}` | the next morning, rotated by rename at 07:30 | generated | 1.2 MB | s2, s6 |
| `registry/hosts_ptp_team.csv`, `spool_ptp_2025-03-04/<host>/messages` | 4 PTP hosts, 40 minutes of ptp4l and phc2sys syslog lines at 1 Hz: an announce timeout and re-lock, a step, a grandmaster change | generated | 2.3 MB | s3, s6 |
| `capture_2025-03-05/` | bo-03 and bo-04 before and after a copytruncate rotation, with how it was captured | generated | 0.2 MB | s4 |
| `rules/alert_rules.toml` | offset for 3 samples, source change, gap over 120 s, output spool | written | 1 KB | s5 |
| `registry/class_changes.csv` | bo-01 promoted to gateway and md-02 retired to back office from 4 March | generated | 1 KB | s6 |
| `month_2025-03/chrony/gw-0{7,8}/` | March 2025 for two gateways, rotated daily (`tracking.log-YYYYMMDD.gz`) | generated, committed:false | 7 MB | s7 |
| `maintenance/windows.csv` | two change windows | generated | 1 KB | s7 |
| `load_200hosts/chrony/h001..h200/tracking.log.1.gz` | 200 hosts × 1 Hz × 2 hours (1.44 M samples) | generated, committed:false | 12 MB | s8 |
| `notes/vendor_eol_2025-01.txt`, `alert_router_handover_2025-09.txt`, `compliance_evidence_request_2025-11.txt` | the trigger, the s9 router handover, the s10 request | written | 2 KB | s1, s9, s10 |
| `check_inputs/` | a broken tracking.log (NaN, NULs, 30 February), a registry naming it, a config with escalation and a mute; never staged | generated | 1 KB | hunts, s9 |
| `truth/clockwatch.json` | per session: per-host evidence (max, intervals, gaps, sample counts), alerts, sources, dated-class evidence, month evidence, load-set extrema | reference engine | 15 KB | all checks |

## Product thinking

**Vision.** Every trading host's clock offset is recorded continuously from the logs the hosts already write, judged
against the tolerance class the host had at the time, with the reference it was locked to; any period on any host can
be shown with its worst divergence, its excursions and the raw samples around them, and the store can prove it was not
edited.

**Who uses it and why.** Eoin runs it; the on-call engineer gets its alerts (through the firm's router from s9); the
FPGA team reads PTP hosts' evidence; compliance gets the quarterly report and the verify output.

**Core domain model.**
- `Host` (name, class history, log kind, team), `ToleranceClass` (max offset).
- `Sample` (host, time, offset ns, source), `Interval` (out of tolerance: start, end, samples, peak), `Gap`.
- `SourceSpan` (host, reference, from, to), `Alert` (rule, host, raised, cleared, ack), `MaintenanceWindow`.
- `EvidenceRecord` (host, minute or raw block, min, max, count, hash of the previous record from s10).

**Hard technical cores.** Parsing two log families into one sample model (chrony's repeating banner and e-notation;
ptp4l plus phc2sys combined per second, nothing when ptp4l is not locked); interval and gap arithmetic that is exact at
the edges; a tailer that survives rename and copytruncate rotation without losing or double-counting samples; judging
each sample against the class in force at its time; downsampling that never loses a peak; a hash chain with migration.

**Done at month 10.** `clockwatch` runs as a daemon on the monitoring host, ingests chrony and PTP spools under both
rotation styles, raises alerts into the firm's router, answers evidence queries per host and period with sources and
maintenance annotations, holds a year of 200 hosts at 1 Hz in a bounded store, and verifies its own hash chain.

**Prompt guards.** Turn 1 of every session says where the files are; Go modules only from the vendor folder; no network.
Prompts quote what Eoin sees (a log line, a status line, a report row), never truth.

**Planted clashes (X):**
- **X1 (s5 → s9): local escalation and mutes.** In s5 Eoin asks for alerts with acks, escalation of an alert nobody
  acknowledged within 15 minutes, and a `mute` command for hosts under maintenance. In s9 the firm's central alert
  router takes over repeats, escalation and silences; clockwatch's own escalation and mutes go, alerts are handed to the
  router's inbox, configs that still set them get a warning.
- **X2 (s2 → s4): rotation.** s2 tails a spool rotated by rename; in s4 platform switches the back-office hosts to
  copytruncate, and his capture shows what that looks like on disk.
- **X3 (s1 → s6): one class per host.** s1's registry gives each host one class; in s6 classes change on dated entries and
  old periods must still be judged by the class they had then.

**Test surface (GUESSES until built):** `clockwatch check --registry F[,F] --classes F --spool DIR [--class-changes F]
[--host H]`; `clockwatch daemon --spool DIR --store F --socket S [--rules F]`; `clockwatch status --socket S`;
`clockwatch ingest --spool DIR --store F`; `clockwatch alerts --store F`, `ack ID --reason R`, `mute H --until T`;
`clockwatch sources H --store F`; `clockwatch evidence host=H from=T to=T --store F [--windows F]`;
`clockwatch report --quarter|--month`; `clockwatch verify --store F`, `export`, `migrate`; `go test ./...`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Evidence from a spool** (add) | replace the dying agent's record: `check` on a day's chrony spool and the registry gives each host's largest offset and its out-of-tolerance intervals | gw-03 212.4 µs, 9 samples from 09:14:08; gw-05 one sample; md-02 gap 10:02:08–10:31:12; bo-02 4 samples over 1 ms | `registry/…`, `spool_2025-03-03/…`, `notes/vendor_eol_2025-01.txt` | B banner lines, B 1 ms class, add `--host` | none (stdlib) |
| 2 | **Daemon and store** (add) | a daemon follows the spool into a bbolt store, across rename rotation; `check` asks it over a Unix socket | 675 samples per host, no gap at 07:30; gw-02 163.9 µs 07:41:04–07:42:08 | `spool_2025-03-04/…` | B rotation re-read, B socket left behind, Q record size | bbolt |
| 3 | **PTP hosts** (support) | ptp4l + phc2sys syslog into the same model; per-second offset = master + phc; no sample while not locked | px-02 gap 06:19:59–06:23:30; px-04 145.211 µs 6 samples; px-01 clean | `registry/hosts_ptp_team.csv`, `spool_ptp_2025-03-04/…` | B s0/s1 lines, B one line per second missing | none new |
| 4 | **Copytruncate** (reliability (fix), X2) | the daemon copes with copytruncate rotation as well as rename (his capture) | bo-03 675 samples, no gap, 1 213 µs 08:05:04–08:05:36 | `capture_2025-03-05/…` | B double count after truncate, add rotation log line | none new |
| 5 | **Alert rules** (add, X1 planted) | alerts by the three rules of the rules file, one JSON line each in the alert spool | gw-03 offset at 09:14:40; bo-02 at 10:45:36; md-02 gap at 10:04:08; gw-06 source ×2; no gw-05 alert | `rules/alert_rules.toml` | B alert per sample, add escalation and mute | BurntSushi/toml |
| 6 | **Traceability and dated classes** (add, X3) | `sources <host>`: which reference each host was locked to, from when to when | gw-06 PPS0 → 10.20.0.11 at 08:40:16 → PPS0 at 09:05:52; bo-01 day 1 clean under 1 ms, day 2 out 08:12:00–08:12:48 | `registry/class_changes.csv` | B class applied retroactively, Q PTP clock identity | none new |
| 7 | **Evidence query and report** (add) | `evidence host= from= to=`: largest offset and when, intervals, gaps, samples; tried on March for two gateways | gw-07 March max 187.3 µs at 03-11 14:04:00; 5 intervals, 03-24 one annotated CHG-4471; gw-08 gap 560 s on 03-27 | `month_2025-03/…`, `maintenance/windows.csv` | B gz rotated files, add report | none new |
| 8 | **A year at 1 Hz** (optimise) | 200 hosts at 1 Hz: per-minute downsampling that keeps extrema, raw samples kept around excursions; storage and ingest targets | h199 255.5 µs at 08:59:59 kept; h118 minute 09:02 min −171.3; ingest ≤ 300 s; store ≤ 20 MB | `load_200hosts/…` | B peak lost in averaging, L memory | none new |
| 9 | **Alerts go to the router** (remove, X1) | clockwatch's own escalation and `mute` go; the alert spool and `ack` stay | one start line per alert with fingerprint; `mute` refused with a message; old config warned | `notes/alert_router_handover_2025-09.txt` | B ends_at missing, B config crash | none new |
| 10 | **Tamper-evident store** (support) | a store whose records carry the hash of the one before, and `verify` | fresh ingest verifies; an edited export fails verify | `notes/compliance_evidence_request_2025-11.txt` | B chain across hosts, Q what to hash | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** Go card: each turn is a 10–15 minute job (a whole feature with its subcommand, output and tests on his
real captures); never a single flag.

### S1 — Evidence from a spool (add)
**Turn-1 intent:** The agent that watches the trading firm's clocks loses support on 30 June and its dashboards are
the only record of clock offsets, while compliance wants a year of evidence that every host stayed within its limit
(`notes/vendor_eol_2025-01.txt`). Eoin wants his own Go tool, `clockwatch`, that builds that evidence from the logs
the hosts already write. First step: `clockwatch check` reads a day's spool of chrony logs
(`spool_2025-03-03/chrony/<host>/tracking.log`) and the registry (`registry/hosts.csv`,
`registry/tolerance_classes.csv`) and prints, per host, the largest offset in µs (to 0.1) and the intervals it was out
of tolerance, with start, end and peak.

**Deps before this session:** none (stdlib); Go modules vendored from s2.

**Hidden checks:**
- gw-03: max 212.4 µs; one interval 09:14:08–09:16:16, 9 samples.
- gw-05: one single-sample interval at 07:02:24 (141.7 µs).
- (rule, turn 4) md-02: one gap 10:02:08 → 10:31:12; 1 242 samples.
- bo-02 is judged by 1 000 µs: interval 10:45:04–10:45:52, 4 samples, 1 384.0 µs.
- (hunt) a tracking.log with NaN, NUL bytes and 30 February (`check_inputs/broken_spool`) does not crash `check`.
- go test passes.

**Fixtures:** `registry/hosts.csv`, `registry/tolerance_classes.csv`, `spool_2025-03-03/chrony/` (12 hosts),
`notes/vendor_eol_2025-01.txt`; check-only `check_inputs/broken_spool/`, `check_inputs/hosts_with_gw09.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parser, evidence |
| 2 | B? | the banner lines are read as samples | parser |
| 3 | B? | bo-02 is shown as out at 200 µs | class limits |
| 4 | add | md-02 logged nothing for about half an hour that morning and `check` does not say so: gaps per host, no sample for more than 64 s, with start and end, and how many samples each host has | gaps, sample count |
| 5 | add | `--host` and a one-line summary per host | output |
| 6 | add | a log that was cut mid-write has broken lines: `check` counts them and names the file and line, and goes on | malformed lines reported, never fatal |
| 7 | wrap | README | — |

### S2 — Daemon and store (add)
**Turn-1 intent:** A check after the fact is not a record: the evidence has to collect itself from now on. First step:
`clockwatch daemon` follows every host's tracking.log in the spool while chrony writes it and keeps the samples in a
bbolt store, also across the rename that logrotate does at 07:30 (`spool_2025-03-04/` shows the result,
`tracking.log.1` and a new `tracking.log`). `check` can ask the running daemon over a Unix socket and shows the same
as for a spool: offsets, intervals, gaps and sample counts.

**Hidden checks:**
- After replaying the 4 March morning with the rename at 07:30, every host has 675 samples and no gap at 07:30.
- gw-02: interval 07:41:04–07:42:08, 5 samples, 163.9 µs (after the rotation).
- `status` lists all 12 hosts with their last sample time 08:59:44 or later (rule, turn 3).

**Fixtures:** `spool_2025-03-04/chrony/` (12 hosts, two files each).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | daemon, store |
| 2 | B? | after the rotation the first half is read again | tailer |
| 3 | add | he wants to see at a glance whether it runs: `clockwatch status` over the same socket, every host with its last sample, samples recorded and current state, and hosts that have gone quiet stand out (R_status) | live state, all registry hosts |
| 4 | B? | a stale socket file stops the daemon from starting | socket |
| 5 | add | the day before is missing from the store: `clockwatch ingest` takes a finished spool such as 3 March into the store afterwards, the same spool twice adds nothing, and it works next to the running daemon (no spec) | backfill, idempotent |
| 6 | support | every new build means a restart: the daemon picks up what the hosts wrote while it was down, rotation included, and the store remembers when the daemon itself was not running, so that such a time is not mistaken for a silent host (no spec) | saved positions, own downtime |
| 7 | Q | what a record holds (explain only) | design |

### S3 — PTP hosts (support)
**Turn-1 intent:** the FPGA team's hosts run linuxptp; their syslog (`spool_ptp_2025-03-04/<host>/messages`) has ptp4l
"master offset" lines (PHC to grandmaster, ns) and phc2sys "CLOCK_REALTIME phc offset" lines (system clock to PHC, ns)
at 1 Hz, plus state changes. The host's offset for a second is the sum of the two; while ptp4l is not locked (no master
offset lines) there is no sample. Gaps for PTP hosts are more than 4 s. Registry: `registry/hosts_ptp_team.csv`.

**Hidden checks:**
- px-02: gap 06:19:59 → 06:23:30 (the announce timeout and re-lock), 2 190 samples.
- px-04: interval 06:31:10–06:31:15, 6 samples, 145.211 µs.
- px-01: no interval, no gap, 2 400 samples.

**Fixtures:** `registry/hosts_ptp_team.csv`, `spool_ptp_2025-03-04/` (4 hosts).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | second log family |
| 2 | B? | s0/s1 lines after the re-lock are dropped | states |
| 3 | B? | seconds where phc2sys printed but ptp4l did not count as samples | combination |
| 4 | add | PTP hosts in the daemon as well | daemon |
| 5 | add | the FPGA team does not know where to look when a host is out: for every excursion and gap on a PTP host, how much came from the grandmaster side and how much from the system clock side, and what ptp4l said just before it (no spec) | two parts of the sum kept, state changes |

### S4 — Copytruncate (reliability (fix), X2)
**Turn-1 intent:** Platform switched the back-office hosts' logrotate to copytruncate, because their log shipper keeps
the files open. Eoin captured a morning on bo-03 and bo-04 (`capture_2025-03-05/`, `HOW_CAPTURED.txt` says how): the
file is copied to `tracking.log.1`, cut to zero bytes in place, and chrony goes on writing to it. First step: the
daemon copes with that as well as with the rename, with no sample lost or doubled and no false gap.

**Hidden checks:**
- bo-03: 675 samples, no gap; interval 08:05:04–08:05:36 (3 samples, 1 213.0 µs) after the truncation.
- bo-04: 675 samples, no gap.
- The rename replay of s2 still gives 675 samples per host.

**Fixtures:** `capture_2025-03-05/` (both hosts and the note).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | rotation |
| 2 | B? | the lines just after the truncation are counted twice | offsets |
| 3 | add | he wants to see that it noticed: every rotation goes into the daemon's log and the store, with host, time and kind, and a command lists them per host, with days when an expected rotation did not come (no spec) | rotation as a recorded event |
| 4 | add | compliance will ask how he knows that nothing was lost: compare the store with the files still on disk, rotated ones included, and list per host the samples only in the file, only in the store or different, or say that they agree (no spec) | independent second count |

### S5 — Alert rules (add, X1 planted)
**Turn-1 intent:** Nobody looks at the evidence until it is too late, so clockwatch has to speak up. First step: the
three rules in `rules/alert_rules.toml`, offset over the class limit for several samples, a change of reference, and a
gap; each alert is one JSON line in the alert spool, from the running daemon and also when a finished spool is taken
into the store. Only the file for now, no syslog yet.

**Hidden checks:**
- From the 3 March spool: gw-03 offset alert at 09:14:40; bo-02 at 10:45:36; md-02 gap at 10:04:08; gw-06 two
  source-change alerts (08:40:16, 09:05:52); no alert for gw-05's single spike.
- (rule R_ack, turn 3) `ack` records the reason in the alert's history.
- (rule R_mute, turn 4) with `mute bo-02` until 12:00, no bo-02 alert is written.

**Deps before this session:** github.com/BurntSushi/toml v1.4.0.

**Fixtures:** `rules/alert_rules.toml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | rules |
| 2 | B? | one alert per sample instead of per excursion | grouping |
| 3 | add | the review wants every alert explained: `clockwatch ack <id> --reason` records who took it and why, `clockwatch alerts` lists the open ones and shows the history of each (R_ack) | alert state, history |
| 4 | add | the desk is busy: alerts go to syslog too, one that nobody acknowledged within 15 minutes goes to the on-call spool, and `clockwatch mute <host> --until <time>` keeps a host under maintenance quiet (R_mute) | X1 planted |
| 5 | B? | the gap alert's time is the next sample, not 120 s after the last | timing |
| 6 | add | before he changes a threshold he wants to know what it does: try a rules file against days already in the store and compare it with the current one, alerts that would come, go or move, per host, without writing any alert (no spec) | rules as a dry run, comparison |

### S6 — Traceability and dated classes (add, X3)
**Turn-1 intent:** Compliance asks which clock each gateway was locked to, not only how far off it was. First step:
`clockwatch sources <host>` lists the references a host followed, each with from and to, taken from chrony's source
column and, for the FPGA team's hosts, from ptp4l's "selected best master clock" lines.

**Hidden checks:**
- gw-06: PPS0 from 06:00:00, 10.20.0.11 from 08:40:16, PPS0 again from 09:05:52.
- px-03: grandmaster 0cc47a.fffe.0a1b2c then 0cc47a.fffe.0a1b2d from 06:12:00.
- (rule, turn 2) bo-01 over 3 and 4 March: no interval on 3 March (judged by 1 ms); interval 08:12:00–08:12:48 on 4 March (judged by
  100 µs).

**Fixtures:** `registry/class_changes.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | sources |
| 2 | add | two hosts changed role on 4 March (`registry/class_changes.csv`): clockwatch takes the dated changes and judges each sample by the class the host had then (R_dated_class) | X3, dated classes |
| 3 | B? | bo-01's 3 March excursion now shows as out | dated classes |
| 4 | add | the next question is whether the bad moments come from the source: per host the time spent on each reference with its largest offset, and for every excursion the reference at that moment and how long since the last change (no spec) | source spans joined with intervals |
| 5 | add | gw-06 fell back to 10.20.0.11 and nobody else noticed: the question turned round, for one reference every host that ever used it, when and for how long, and at each moment how many hosts hung on it, so he sees what one server takes down (no spec) | the same spans read by reference |
| 6 | Q | what to call a PTP reference (explain only) | naming |

### S7 — Evidence query and report (add)
**Turn-1 intent:** The question in the review will be "show me gw-07 for that month", for any host and period. First
step: `clockwatch evidence host=gw-07 from=… to=…` answers it from the store: the largest offset and when it was,
every interval out of tolerance, the gaps, and how many samples it rests on. He tries it on March for gw-07 and gw-08
(`month_2025-03/`, one log per day, the old ones gzipped).

**Hidden checks:**
- gw-07, March: max 187.3 µs at 2025-03-11 14:04:00; 5 intervals; the 2025-03-24 03:10:08 interval carries CHG-4471
  (rule, turn 3).
- gw-08, March: gap 2025-03-27 21:59:44 → 22:09:04 (560 s); interval on 2025-03-12 01:20 annotated CHG-4402
  (rule, turn 3).
- 167 400 samples for gw-07.

**Fixtures:** `month_2025-03/chrony/gw-07/`, `month_2025-03/chrony/gw-08/`, `maintenance/windows.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | query |
| 2 | B? | the gzip files are skipped | input |
| 3 | add | some of these excursions were planned work: `maintenance/windows.csv` has the change windows, and intervals and gaps inside one carry its change number and owner, with the unexplained ones counted apart (R_windows) | annotation by overlap |
| 4 | add | an auditor does not believe a summary line: for each interval the raw samples from a minute before to a minute after, with the reference, in the output and as a CSV file per interval (no spec) | raw data behind an interval |
| 5 | add | compliance wants it every month and every quarter for all hosts: a report built on the same query, one summary line per host against its limit, then each excursion with its explanation or "unexplained", as text and CSV (no spec) | many hosts, one query |
| 6 | B? | an interval spanning midnight is split in two | edges |

### S8 — A year at 1 Hz (optimise)
**Turn-1 intent:** the FPGA team wants 1 Hz for all 200 hosts for a year; the store can't keep every sample. Keep
per-minute records (min, max, mean, count) and the raw samples only around out-of-tolerance intervals, so no peak is ever
lost. `load_200hosts/` (200 hosts × 2 hours at 1 Hz) is the test: ingest within 5 minutes on the monitoring box, store
under 20 MB for this set, and queries answer from the minute records.

**Hidden checks:**
- h199's 255.5 µs at 08:59:59 is the reported max; h017's 93.4 µs at 09:41:27 likewise.
- h118, minute 09:02: min −171.3 µs, max 11.31 µs.
- Ingest of the set ≤ 300 s; store ≤ 20 MB.

**Fixtures:** `load_200hosts/` (200 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | downsampling |
| 2 | B? | the minute's max is the mean of the peaks | extrema |
| 3 | L | memory during ingest | streaming |
| 4 | add | his own store from the past weeks still holds every sample: bring it to the new form in place while the daemon is stopped, say what it was and is in size, and show per host that largest offset, intervals and gaps are the same as before (no spec) | existing data converted, evidence unchanged |

### S9 — Alerts go to the router (remove, X1)
**Turn-1 intent:** All teams now send alerts to the infrastructure team's central router, and tools must not escalate
or silence on their own any more (`notes/alert_router_handover_2025-09.txt`). First step: clockwatch's own escalation
and `mute` go; someone who types `mute` is told that silences live in the router. The alert spool and `ack` stay, they
are part of the evidence. Handing the alerts over comes after that.

**Hidden checks:**
- From the 3 March spool, the inbox has the gw-03, bo-02, md-02 and gw-06 alerts with "alertname", "host",
  "starts_at" and "fingerprint" (rule, turn 2).
- `mute bo-02 --until …` is refused with a message saying silences live in the router.
- A config with `escalate_after_minutes` and a mute (`check_inputs/config_with_escalation.toml`) loads with a warning,
  no crash (rule, turn 4).

**Fixtures:** `notes/alert_router_handover_2025-09.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | add | now the handover itself: each alert goes into the router's inbox file in the format of the note, one line when it starts and one when it clears (R_inbox) | router format, start and end |
| 3 | B? | ends_at lines carry a new fingerprint | router format |
| 4 | support | the configs on the monitoring hosts still set an escalation time and mutes: they load with a warning that names each dead setting, and a command writes a cleaned config and lists the mutes that somebody has to enter in the router (R_old_config) | old settings, migration |
| 5 | add | the router will not always be there: alerts that could not be handed over wait in the store and go out later in order, none twice, and `status` shows how many are waiting (no spec) | delivery state, retries without repeats |
| 6 | wrap | README and changelog | — |

### S10 — Tamper-evident store (support)
**Turn-1 intent:** For the year-end review compliance wants proof that nobody edited the evidence afterwards
(`notes/compliance_evidence_request_2025-11.txt`). First step: a new store in which each record carries the hash of
the one before it, and `clockwatch verify`, which walks the chain and says how many records are good or which one
breaks it. What the store answers stays the same. The old stores come next.

**Hidden checks:**
- After ingesting the 3 March spool, `verify` passes and reports the record count.
- An export with one offset edited fails `verify` (non-zero exit, the record named) (rule, turn 4).
- Evidence for gw-03 is unchanged (212.4 µs, 9 samples).

**Fixtures:** `notes/compliance_evidence_request_2025-11.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | chain |
| 2 | B? | one chain across hosts breaks on concurrent writes | design |
| 3 | support | a year of evidence sits in the old store: `clockwatch migrate` carries every record over into the chained one, proves that nothing is missing or changed, can be run again after a stop, and leaves the old file alone (no spec) | migration with its own proof |
| 4 | add | the auditors want to check on their side: an export of one host's evidence for a period carries the hashes, and `verify` works on the exported file without the store (R_export) | audit |
| 5 | L | verify over the whole year takes too long to run every night: check only what is new since the last good run, keep the last verified point outside the store, and still find an edit further back when the full check runs (no spec) | incremental verify, trust anchor |

## Concerns

- **Removal story:** escalation and `mute` (s5) are superseded by the firm's central alert router (s9), not removed after
  an incident.
- **No fix presumes a bug:** s4 brings a new rotation style with a real capture; s2 only asked for rename.
- **Daemon checks** replay files into an empty spool at accelerated pace; the adapter writes, renames, copies and
  truncates files like logrotate. The test is the recorded evidence, not timing.
- **v1 → v2 migration** (s10) can only be exercised on the persona's own store; checks cover verify and the evidence.
- Regulatory wording stays generic (RTS 25's 100 µs for HFT gateways is public); no claim about where the requirement now
  sits.
