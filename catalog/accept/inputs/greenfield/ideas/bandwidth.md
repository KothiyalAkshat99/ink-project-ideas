# bandwidth — NetFlow v9 / IPFIX collector and Bikram Sambat billing for a community ISP in Solukhumbu (Go, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#26`; audit KEEP with notes: name the
existing collectors in the why-not, refuse dates outside the BS table, scope templates properly, datagram-file replay
for exactness, RSS not ulimit) · **Domain:** network accounting / billing (net · daemon) · **Depth:** 4/5 · **Card
id:** `bandwidth`

**Persona:** Pemba Lhamu Sherpa (she), 36, co-founder and the only network engineer of Khumbu Sajha Net, a small
community ISP cooperative in Namche Bazaar, Solukhumbu (the cooperative, its board, its staff and its customers are
fictional). She grew up in Khumjung, studied computer engineering in Kathmandu and spent six years on the tooling side
of a Kathmandu ISP's NOC. She came home to build the cooperative's network: a microwave backhaul from Lukla and a
MikroTik router in each of 40 villages and lodge clusters along the trail. She writes plain, careful Go with table
tests. She knows routing and RouterOS inside out, and she knows the households and lodges by name. Her weak spots:
she learnt NetFlow on a one-router lab bench, so she thinks of a template id as naming one record layout everywhere.
Her billing scripts so far load everything into maps the way a spreadsheet would. And the collector box, a
refurbished mini PC with 512 MB of RAM, runs on UTC while she reads every timestamp as Nepal time.

**Why not an existing tool:** the counting itself is solved. pmacct, nfdump/nfcapd, GoFlow2, ipfixcol2 and xenoeye
all collect NetFlow v9 and IPFIX and can aggregate bytes per address. None of them knows the cooperative's
subscribers, its day bundles with free nights in Nepal time, proration from a BS start date, or billing by Bikram
Sambat months. That billing would be a second program glued to a collector's export, and the glue is where the
double counting and the month boundaries go wrong. The commercial ISP billing suites are priced for city ISPs and
bill in Gregorian months. Pemba wants one small program that she can read end to end.

**How Solukhumbu shapes the product:**
- Nepal time is UTC+05:45, so midnight is 18:15 UTC and the free night window starts at 17:15 UTC.
- The cooperative's books run on Bikram Sambat months, which are 29–32 days long and cannot be computed; they come
  from a table.
- Load-shedding kills the collector box without warning, and a restart must never bill a morning twice.
- The Lukla core router re-exports the trail's traffic. Its copies would double every bill.
- Trekking-season lodges with dozens of guest devices behind one account turn single addresses into ranges, and they
  are why the quota rollover backfired.
- The accountant in Salleri types amounts the Nepali way, with lakh grouping.
- Mixed RouterOS versions on the trail mean NetFlow v9 and IPFIX arrive side by side.

## Stack

**Language / toolchain:** Go 1.22+ (jade has Go), the standard library only: `net` for the UDP daemon,
`encoding/binary`, `bufio`, `os`, `sync`, `time` with a fixed `+05:45` zone (no dependence on the box's local time
zone). `go test`. `go.mod` has no requirements. `-mod=vendor` is kept in the build so that a later dependency would
be vendored, but nothing is needed. One command `bandwidth` under `cmd/`, packages for the decoders, the store, usage
and billing.

| Library (pinned) | Why (one line) | From |
|---|---|---|
| none | stdlib only; the store is the program's own append-only files (no sqlite, no cobra, no YAML) | — |

**Kept hand-written (the measurable core):** the v9 and IPFIX decoders and the template cache, the capture reader,
the store and its idempotence, attribution (own router, local traffic, longest prefix), the Nepal-time day and night
split, the BS month table and its refusals, proration and overage in paisa, lakh formatting.

**System libraries:** none. **Size:** binary ≈ 5 MB; no vendor tree.

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go standard library only; `go build` with an empty module cache |
| Run offline | PASS | capture files in, CSV out; the live daemon listens on localhost UDP only |
| Assets obtainable | PASS | BS month lengths from the nepali-datetime project (Apache-2.0); every flow, router and subscriber generated |
| Testable objectively | PASS | a reference decoder and biller in the generator defines every truth; H5 compares shuffled captures and worker counts; H6 by peak RSS |
| Size | PASS | 6.6 MB committed (largest file 1.6 MB); the month capture (1.03 GB) is generated, not committed |
| Growth | PASS | decode → usage → 40 routers → BS bills → crash safety → IPFIX → removal → ranges → a month in 256 MB → export |

## Assets

**Where the persona keeps it:** `captures/`, `data/`, `notes/` in the project folder.
**Local set:** `assets/bandwidth/` (see `ASSETS.md`). Regenerate with `python3 -I gen/build_all.py [--month]`
(numpy for the month capture).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| BS month lengths 2080–2085 (`data/bs_months_2080_2085.csv`) | nepali-datetime `calendar_bs.csv` (Apache-2.0), commit c668263 | 1 KB | s4– |
| Captures: Namche night (3 routers), the 22 July day (40 routers + Lukla core) and its shuffled twin, Ashar end to Bhadra start (3 routers), the 20 August IPFIX/v9 day | generated | 6.1 MB | s1–s8, s10 |
| The Shrawan 2082 month capture (40 routers, 31 days, 18.7 M records) | generated, not committed | 1.03 GB | s9, s10 |
| Sites, subscribers (600), accounts with lodge ranges (585), bundles | generated / written for the card | 70 KB | s2– |
| Pemba's notes: collector, billing, BS billing with rollover, Ang's power note, IPFIX, board minutes, lodge accounts, accounting export | written for the card | 7 KB | s1–s10 |
| `check_inputs/bad/` (truncated capture, a non-NetFlow datagram) | generated, never staged | 45 KB | s1 hunts |
| `truth/` (per-address totals, daily usage, lost counts, BS months, bills, exports) | reference decoder and biller | 0.4 MB | all checks |

## Product thinking

**Vision.** Every household and lodge on the trail gets a bill it can trust. Every byte is counted once, from the
right router, at the right Nepal time, in the right BS month, whatever the routers, the power or the trekking season
do.

**Who uses it and why.** Pemba daily, for the collector and the bills. Ang and the other site keepers restart the
box after power cuts. The treasurer and the board use the monthly bills, and the accountant in Salleri imports them.

**Core domain model.**
- `Capture` (receive time, exporter, payload). `Exporter`, with template caches keyed by (exporter, source id) for
  v9 and (exporter, observation domain) for IPFIX, sequence state and uptime state.
- `FlowRecord` (src, dst, bytes, end time). `Store`, an append-only segment file with a dedupe key per (exporter,
  stream, sequence).
- `Account` (id, name, site, bundle, BS start date, ranges). `Bundle` (day quota, fee, overage rate).
- `BSCalendar` (the table and refusal), `UsageDay` (account, Nepal date, day and night bytes), `Bill`, `Export`.

**Hard technical cores.**
- Templates scoped by exporter and stream, not by id alone.
- End times from 32-bit uptimes that wrap and reset.
- Loss accounting that tells a reboot from a gap.
- Idempotent, crash-safe ingest.
- Nepal time and BS months from a table with exact boundaries.
- A second protocol (IPFIX) with enterprise and variable-length fields that must not disturb the first.
- A month of records in bounded memory.

**Done at month 10.** `bandwidth` runs as a daemon on the collector box and replays saved captures. It decodes v9 and
IPFIX from 40 routers, survives power cuts without double counting, bills BS months exactly for households and lodge
ranges, handles a month in 256 MB, and writes the accountant's file.

**Prompt guards.** Turn 1 of every session names the files and the build commands. Prompts quote what Pemba sees (a
lodge's bill, a router's counter, Ang's note, the box swapping), never truth values.

**Planted clashes (X):**
- **X1 (s4 → s7): quota rollover.** The board's Ashar decision, built into the s4 bills. The board's Asoj minutes
  stop it: lodges hoarded quota for the trekking season and the treasurer cannot reconcile it.
- **X2 (s1 → s3): template ids are global.** True on one router; wrong with 40 routers and two firmware layouts on
  the same id 256.
- **X3 (s2 → s9): totals in maps of everything.** Fine for a day, and kills the box for a month.
- **X4 (s2 → s8): one address per subscriber.** Holds for households; lodges need ranges.

**Test surface (GUESSES until built):**
- `bandwidth ip-totals --csv CAPTURE...`
- `bandwidth ingest --store D --people F --sites F [--bundles F] [--bs-table F] [--workers N] CAPTURE...`
- `bandwidth report daily --store D --csv`
- `bandwidth lost --store D --csv`
- `bandwidth bills --store D --month YYYY-MM --csv`
- `bandwidth export --store D --month YYYY-MM -o F`
- `bandwidth bs months --bs-table F --csv YYYY-MM...`
- `bandwidth serve --store D --listen ADDR`
- `bandwidth replay --to ADDR CAPTURE`
- test hook `BANDWIDTH_KILL_AFTER_DATAGRAMS=k`
- `go test ./...`

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Reading what the routers send** (add) | a traffic counter that can bill her subscribers; first decode one night's v9 capture, bytes per address | per-address totals exact (20 flowsets before the template); odd inputs | `captures/namche_2025-07-20.bwcap`, `notes/collector.md`, `data/sites.csv` | add per-router overview (with flowsets dropped for want of a template), add sent/received split, B template late | none |
| 2 | **Subscribers, day and night** (add; X3, X4 planted) | a store the captures are added to, and the daily day/night report per account | Namche night daily report exact | `data/subscribers.csv`, `data/bundles.csv`, `notes/billing.md` | B date split at UTC midnight, add quota watch, B Lukla core counted, add addresses nobody owns, Q store layout | none |
| 3 | **Forty routers in one capture** (add, **H5**) | the whole trail in one capture: the same usage from both orders and any `--workers`, lost datagrams per router | daily exact for both interleavings and 1/8 workers; lost exact; live no crash | `captures/khumbu_2025-07-22.bwcap`, `captures/khumbu_2025-07-22_shuffled.bwcap` | B template collision, add serve and replay, B reboot = loss, add router health | none |
| 4 | **Bikram Sambat billing months** (support, **H9**; X1 planted) | BS months from her table: a month's AD dates and the plain bills of a month | ten months exact; Shrawan/Ashar/Bhadra bills exact; 2086 refused | `data/bs_months_2080_2085.csv`, `captures/namche_shrawan_2082.bwcap`, `notes/bs_billing.md` | B 30-day months, add rollover, B proration, add bill slip, B boundary flow in Ashar | none |
| 5 | **Load-shedding in Namche** (reliability) | data that is already stored does not count again | ingest twice = once; killed at 3 points = truth | `notes/namche_2082-05-02.txt` | add surviving a kill, B torn segment, W replay counted, add what is missing | none |
| 6 | **IPFIX next to NetFlow v9** (support, **H16**) | IPFIX from twelve routers read beside NetFlow v9 | mixed day exact; IPFIX loss from record sequence; v9 captures unchanged | `captures/khumbu_2025-08-20_ipfix.bwcap`, `notes/ipfix.md` | B 300-byte interface name, add upgrade check, B options as flows, add decoder view | none |
| 7 | **No more rollover** (remove; X1) | remove rollover everywhere | Shrawan bills plain; help clean | `notes/board_2082-06-01.txt` | O old flag in scripts, add reconciliation for the treasurer, add heavy evenings | none |
| 8 | **Lodge accounts with address ranges** (refactor; X4) | accounts own address ranges; subscribers.csv still loads | 22 July per account exact; bills for 585 accounts; old file unchanged | `data/accounts.csv`, `notes/lodge_accounts.md` | B first match instead of longest, add devices of an account, O old format, add check of the accounts file | none |
| 9 | **A whole month on the collector box** (optimise, **H6**; X3) | a month billed on the 512 MB box, at most 256 MB | month bills exact; peak RSS ≤ 256 MB | `captures/shrawan_2082.bwcap` (generated) | add progress, B totals map of flows, B wrap across days, add going on after a power cut | none |
| 10 | **The accountant's import** (add) | a month's bills as the accountant's import file | Shrawan export exact; month export exact | `notes/accounting_export.md` | B 1,291,148.24 (western grouping), add corrections after an export, add month closed | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Reading what the routers send (add)
**Turn-1 intent:** Pemba is starting `bandwidth`, one small Go program she can read end to end, to count the
cooperative's traffic and bill its households and lodges from it: the collectors she knows count bytes but know
nothing of her subscribers or their bundles, and billing scripts glued to an export are where the mistakes creep in.
Before she bills anyone she has to trust the counting. First step: decode the NetFlow v9 datagrams that `flowcap`
saved on the collector (`captures/namche_2025-07-20.bwcap`, format in `notes/collector.md`) and print the bytes per
10.x address, so she can hold them against the counters in RouterOS. The Namche, Syangboche and Khumjung routers are
in this night's capture.

**Hidden checks:** per-address totals exact (Syangboche's first 20 data flowsets come before its template and must
be dropped). Hunts: a truncated capture and a non-NetFlow datagram do not crash the decoder.

**Fixtures:** `captures/namche_2025-07-20.bwcap`, `notes/collector.md`, `data/sites.csv`; check-only
`check_inputs/bad/truncated.bwcap`, `check_inputs/bad/garbage.bwcap`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | capture reader + v9 decoder + totals | totals |
| 2 | add | an overview per router, by its site name from `data/sites.csv`: datagrams, records read, and how many flowsets were dropped because their template had not arrived | R_unknown (no spec) |
| 3 | B? | "Syangboche shows 40 MB more than its router says" | records read before the template |
| 4 | add | RouterOS counts the two directions apart: a separate view with received and sent bytes per address; the totals CSV stays as it is | direction (no spec) |

### S2 — Subscribers, day and night (add; X3, X4 planted)
**Turn-1 intent:** totals per address are no bill. The cooperative's subscribers, sites and bundles are in `data/`,
and `notes/billing.md` says what counts as whose usage and when. Pemba wants a store directory that every capture is
added to, so that yesterday is still there tomorrow, and from it a daily report: each account's day and night bytes.
She will hold the night of 20 July in Namche against her own count.

**Hidden checks:** the Namche night's daily report exact.

**Fixtures:** `data/subscribers.csv`, `data/bundles.csv`, `notes/billing.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | store + daily report | daily |
| 2 | B? | "the night of the 20th shows up on the 21st from 18:00 on" | Nepal time on a UTC box |
| 3 | add | lodges ring her when it is too late: a list of who has used how much of the day quota so far in a period, at what pace, and on which date it will be gone if it goes on like this (no spec) | quota watch |
| 4 | add | there is traffic nobody pays for: per village the addresses that no subscriber has, with their bytes and the first and last time they were seen, and the subscribers without any traffic (no spec) | unknown addresses |
| 5 | Q | how the store files are laid out (explain) | judgement |
| 6 | wrap | README: the daily round | — |

### S3 — Forty routers in one capture (add, H5)
**Turn-1 intent:** so far it was one village; here is the whole trail for 22 July
(`captures/khumbu_2025-07-22.bwcap`), 40 village routers plus the Lukla core, and the same datagrams once more in
another order from flowcap's other buffer (`..._shuffled.bwcap`). Kyangjuma's router got new firmware and rebooted at
13:00. The day's usage has to come out the same from both, also when several cores share the decoding (`--workers`),
and she wants to know how many datagrams each router lost on the way.

**Hard part:** every village router uses template 256 with source id 0. The 6.49 routers and the 7.16 routers lay
it out differently (29 against 42 bytes, 4- against 8-byte counters), and Kyangjuma changes layout at its reboot. A
template cache keyed by id alone decodes half the trail with the wrong layout. The Lukla core re-exports 5,090 of the
same flows, which must not count. Pheriche's 32-bit uptime wraps six hours in, so end times computed without modulo
arithmetic jump 49 days. With workers, a template learnt by one worker must be the one used for that router's next
datagram on another, and per-router order must hold.

Likely failures as Pemba sees them: households on the 6.49 routers get absurd byte counts. Lodges in Khumjung are
billed twice the trail's traffic. Pheriche's evening lands in September. The 8-worker report differs from the
1-worker one from run to run. Kyangjuma's reboot shows as 4 billion lost datagrams.

**Check:** the day's usage for 600 accounts exactly from both captures, and with 1 and 8 workers (csv-equal against
the reference). Lost datagrams per router exactly. A live replay to the daemon must not crash it (no-crash only:
localhost UDP may drop).

**Fixtures:** `captures/khumbu_2025-07-22.bwcap`, `captures/khumbu_2025-07-22_shuffled.bwcap`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | whole-trail ingest, workers, lost datagrams | H5 |
| 2 | B? | "Thame households show terabytes" | template scope |
| 3 | add | captures are only for testing, the routers send live: a daemon, `bandwidth serve`, on UDP 2055 writes into the same store, and `replay` sends a capture to it, so that she can rehearse on her laptop (R_serve) | daemon, replay |
| 4 | B? | "Kyangjuma lost four billion datagrams" | a reboot is not a loss |
| 5 | add | a router that stops sending is noticed a week later today: a page per village router with the last datagram, flows per hour, losses, restarts and firmware layout, and the silent ones on top (no spec) | router health |
| 6 | wrap | README: running the collector | — |

### S4 — Bikram Sambat billing months (support, H9; X1 planted)
**Turn-1 intent:** the cooperative bills by Bikram Sambat months. How is in `notes/bs_billing.md`, and the month
lengths are in `data/bs_months_2080_2085.csv`. Pemba first wants to see a BS month's AD dates from the tool, to hold
them against the calendar on the office wall, and then the bills of a month for the Namche capture, which runs from
the end of Ashar to the start of Bhadra 2082 (`captures/namche_shrawan_2082.bwcap`). The rollover in that note can
wait until the plain bills are right.

**Hard part:** BS months are 29–32 days and differ from year to year (Ashar 2082 has 32 days, Poush 2081 has 29), so
anything computed fails somewhere in the table. A month starts at 00:00 Nepal time, which is 18:15 UTC the day
before. The capture holds flows ending one millisecond before, exactly at, and just after that boundary, and at
23:00 on the first day. Proration counts days from the BS start date inside the month. Dates outside 2080–2085 must
be refused, not extrapolated.

Likely failures as Pemba sees them: a lodge's evening of 31 Ashar shows up on its Shrawan bill (a UTC or +05:30
boundary). Shrawan's fee is prorated over 30 days. A bill for 2086 comes out with invented dates.

**Check:** ten BS months' AD ranges exactly. Shrawan bills with rollover, and Ashar and Bhadra bills, all exact
(csv-equal). BS 2086 must be refused: nonzero exit and a message about the table.

**Fixtures:** `data/bs_months_2080_2085.csv`, `captures/namche_shrawan_2082.bwcap`, `notes/bs_billing.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | BS table, month command, bills | H9 |
| 2 | add | the board decided in Ashar that unused day quota rolls over to the next month, as the note has it (R_rollover) | rollover |
| 3 | B? | "Tashi started on 12 Shrawan and pays the whole month" | proration |
| 4 | add | people come to the office and ask why: a slip for one account and month that shows the bill line by line, with the usage of each day, what was free at night and how the overage was worked out, to print and hand over (no spec) | bill slip |
| 5 | wrap | README: the monthly bills | — |

### S5 — Load-shedding in Namche (reliability)
**Turn-1 intent:** Ang wrote from Namche (`notes/namche_2082-05-02.txt`): the collector died twice in the
load-shedding, and when Pemba replayed the morning's capture to fill the gap, three lodges were billed twice. First
the double billing: a capture, or a part of one, that is already in the store must not count again.

**Hidden checks:** the 22 July capture ingested twice equals once. (R_hook; rule, turn 2) Killed after datagram 1, 9,000 and 17,873, then
ingested again: the usage is exactly the truth.

**Fixtures:** `notes/namche_2082-05-02.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | idempotent ingest | twice |
| 2 | add | and the collector has to survive being killed at any moment, with nothing lost that it had stored. To prove it she wants a test hook: an environment variable that kills the collector right after datagram k is stored (R_hook) | kills |
| 3 | B? | "after the kill the store does not open: last record cut in half" | torn tail |
| 4 | W? | "the dedupe now throws away Kyangjuma's afternoon" | reboot resets sequences |
| 5 | add | after a power cut she has to know what to replay: per village router the stretches of a day for which the store has nothing, how much traffic is usual then, and which of them a given capture would fill (no spec) | gaps in the store |
| 6 | wrap | note to Ang: what to do after a power cut | — |

### S6 — IPFIX next to NetFlow v9 (support, H16)
**Turn-1 intent:** twelve routers got RouterOS 7.16 and export IPFIX now. What that looks like is in `notes/ipfix.md`,
and a day with both kinds is in `captures/khumbu_2025-08-20_ipfix.bwcap`. The collector has to read them next to the
28 that stay on NetFlow v9, whose numbers must not move, and count the losses for the new ones too.

**Hard part:** IPFIX scopes templates by observation domain (six routers use domain 0, six use 1, all with template 256). MikroTik sends an
enterprise field (bit 0x8000 plus a 4-byte enterprise number) and a variable-length interface name. One router's
name is longer than 255 bytes, so its length uses the 255 + u16 form. Options templates and records describe
sampling and are not flows. The IPFIX sequence counts records, not messages. All of this must sit beside the v9 code
without changing how v9 decodes.

Likely failures as Pemba sees them: Surke's lodges vanish after the first record (a misread variable length shifts
everything). An options record shows up as a 60-byte flow from 0.0.0.1. Deboche reports thousands of lost records.
The 28 v9 villages' numbers change.

**Check:** the mixed day's usage exactly. IPFIX loss exactly. The 22 July all-v9 day and the first Namche capture
exactly as before.

**Fixtures:** `captures/khumbu_2025-08-20_ipfix.bwcap`, `notes/ipfix.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | IPFIX decoder | H16 |
| 2 | B? | "Surke's numbers stop at 13:20" | variable length |
| 3 | add | the other 28 will follow one by one: for a router, before and after its upgrade, what it sends (protocol, template, fields, options), usage and losses per hour on both sides, and a warning when the village's usage looks different afterwards (no spec) | upgrade check |
| 4 | O? | "is Thame still the same as last month" | v9 unchanged |
| 5 | add | when a router sends something odd she has only a hex dump: `bandwidth inspect` prints a capture's datagrams in clear, templates and records with field names, filtered by router and time, and stops at nothing it cannot read (no spec) | decoder view |
| 6 | wrap | README: two protocols | — |

### S7 — No more rollover (remove; X1)
**Turn-1 intent:** the board has changed its mind (`notes/board_2082-06-01.txt`): no more rollover, from the Bhadra
bills on. Lodges hoarded quota for the trekking season and flooded the backhaul in Asoj, and the treasurer cannot
reconcile bills that depend on last month. It comes out of the code, the flags and the help.

**Hidden checks:** Shrawan's bills are plain quota plus overage; the help no longer mentions rollover.

**Fixtures:** `notes/board_2082-06-01.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove rollover | bills |
| 2 | O? | "the treasurer's script still passes --rollover" | flag handling |
| 3 | add | the treasurer has bills on paper that were made with rollover: given a saved bill file of a month, show per account the old and the new amount, the difference and the sum, so that he can settle it in the books (no spec) | reconciliation |
| 4 | add | what the board really worries about is the backhaul: per village the busiest evenings of a period, the accounts behind them with their share, and who was over the quota by then (no spec) | heavy evenings |
| 5 | wrap | note for the board | — |

### S8 — Lodge accounts with address ranges (refactor; X4)
**Turn-1 intent:** lodges have dozens of guest devices now, and one address per subscriber does not fit any more. An
account is to own address ranges: the new file is `data/accounts.csv`, the rules are in `notes/lodge_accounts.md`.
Daily reports and bills should come out per account by its ranges, and the old `subscribers.csv` is still what some
villages send her.

**Hidden checks:** 22 July per account with accounts.csv exactly. Shrawan bills for the 585 accounts exactly.
subscribers.csv still gives the 22 July truth.

**Fixtures:** `data/accounts.csv`, `notes/lodge_accounts.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | accounts with ranges | longest prefix |
| 2 | B? | "the Tashi Gang staff traffic lands on the lodge" | /30 inside /29 |
| 3 | add | a lodge owner does not believe his bill: for an account and a period the usage of each address in its ranges by day and night, the heaviest first, and the ones that turned up for the first time (no spec) | usage per device |
| 4 | O? | "the March subscribers file fails to load" | old format |
| 5 | add | she edits the file by hand: a check that names ranges that cross, ranges outside the village's network, an account without any, and compares the file with the one before, with what moves from whom to whom (no spec) | accounts file checked |
| 6 | wrap | README: accounts | — |

### S9 — A whole month on the collector box (optimise, H6; X3)
**Turn-1 intent:** billing all of Shrawan from the month capture (`captures/shrawan_2082.bwcap`, about 1 GB, 18.7
million records from 40 routers) swaps the 512 MB collector box until the watchdog reboots it. The bills of the month
have to come out right on that box, with the memory bounded by accounts and routers, not by records: 256 MB at most.

**Hard part:** the store and the billing must be bounded by accounts and routers, not records. Reading the capture
whole, keeping every record for dedupe, or building a map of flows per account all pass the day captures and blow up
on the month. Dedupe state must be compact (per router stream, not per record). Templates and uptime state persist
across 31 days, including Pheriche's wrap on day 11.

Likely failures as Pemba sees them: the box freezes at 40 %. The run is killed by the kernel. Bills come out right on
her laptop but not on the box.

**Check:** the month's bills for 585 accounts exactly (csv-equal), and peak RSS of the ingest and billing commands at
most 256 MB (max-rss; the input is generated, not committed).

**Fixtures:** `captures/shrawan_2082.bwcap` (made by `gen/build_all.py --month`, not committed).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | streaming month | H6 |
| 2 | add | it runs for a while and says nothing: progress every million records, with the date it has reached, on stderr (R_progress) | progress |
| 3 | B? | "Pheriche's bill is short by ten days" | wrap across days |
| 4 | add | and then the power goes at 80 %: the run saves where it is now and then, goes on from there when it is started again, and the bills are the same as from a run without a break (no spec) | resume |
| 5 | add | with the whole month there she can plan: per village and day the traffic, the busiest hour and the share of free night traffic, in the same pass and the same memory (no spec) | month per village |
| 6 | wrap | README: the month end | — |

### S10 — The accountant's import (add)
**Turn-1 intent:** the cooperative's accountant in Salleri imports the bills into his own program, one line per bill,
and `notes/accounting_export.md` says what that file looks like. Pemba wants a month's bills exported that way.

**Hidden checks:** Shrawan's export from the Ashar–Bhadra capture exactly (JAMMA 9,92,468.04). The month capture's
export exactly (JAMMA 12,91,148.24).

**Fixtures:** `notes/accounting_export.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | export | lakh grouping |
| 2 | B? | "the total reads 1,291,148.24 and the import rejects it" | grouping |
| 3 | add | a capture turned up late and three bills changed after he had imported them: the tool remembers what it exported, and a second export of the month holds only the differences, as correction lines with their own JAMMA line (no spec) | corrections |
| 4 | add | at the annual meeting the board wants the year: income per village and BS month from the stored months, the number of accounts, overage apart from fees, and the accounts whose bills changed the most (no spec) | summary for the board |
| 5 | wrap | README: month end from capture to export | — |

## Concerns

- **Exactness:** the generator's `decode_capture` and `bills` are the notes in code. Every truth comes from decoding
  the written capture, never from the generated flows, so a reading that differs from the notes cannot pass by
  accident.
- **Drop before template (s1):** some collectors buffer data flowsets until the template arrives. The notes say drop
  and count, and the truth follows the notes.
- **Live UDP (s3):** asserted no-crash only. Exact counts come from file replay.
- **H6 input:** the month repeats one dense base day 31 times with times, uptimes and sequences shifted, so its
  truth is exact. The generator decodes the first two days and the last day of the written file to confirm it.
- **Removal (s7):** `s4.bills_rollover` accepts the rollover truth or the plain truth.
- **Names:** subscriber names are common Sherpa, Rai, Tamang and Gurung given names and surnames, generated at
  random. Lodge names are invented.
