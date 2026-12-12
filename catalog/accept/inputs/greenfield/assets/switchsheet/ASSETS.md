# switchsheet assets: 11 kV networks, written schedules, an outage register and the IEEE test feeders

`gen/build_all.py` (stdlib only, deterministic) generates everything except `samples/opendss/`, which holds real files
fetched once on 2026-12-12 from the OpenDSS test repository and committed as fetched.

**Real source (samples/opendss/):** IEEE PES distribution test feeders as redistributed by the OpenDSS project,
repository `dss-extensions/electricdss-tst`, branch master, path `Version8/Distrib/IEEETestCases/`. Licence: the
repository's `License.txt` (BSD-3-Clause style: Copyright (c) 2008-2024 Electric Power Research Institute, Inc. and
(c) 2018-2024 DSS-Extensions contributors; redistribution with the notice retained), copied alongside as
`samples/opendss/License.txt`.

| File | URL (raw.githubusercontent.com/dss-extensions/electricdss-tst/master/...) | sha256 |
|---|---|---|
| `IEEE13Nodeckt.dss` | `Version8/Distrib/IEEETestCases/13Bus/IEEE13Nodeckt.dss` | 033ccd4005c6538e9de5b2218e83001802ce14fbc5b6c312896ae8cbc5d4a504 |
| `ieee34Mod1.dss` | `Version8/Distrib/IEEETestCases/34Bus/ieee34Mod1.dss` | 648f12f7f611ccf89bce68aea2142f0225ddcba78e81d16bd02e52e3a4b058f8 |
| `IEEE123Master.dss` | `Version8/Distrib/IEEETestCases/123Bus/IEEE123Master.dss` | c92a69d9b218b1b2646ec7911783826229309038e72f16b848304c0457c0a54d |
| `IEEE123Loads.DSS` | `Version8/Distrib/IEEETestCases/123Bus/IEEE123Loads.DSS` | fd28f52836205506a1980b52c5a7e12ca585aa626c52a6249502c1c3b2fc2255 |
| `IEEE123Regulators.DSS` | `Version8/Distrib/IEEETestCases/123Bus/IEEE123Regulators.DSS` | cd6ad77980dc018631ce39faab528afce40b0b9a50a6bc1c9ac8049ffb8207d7 |
| `License.txt` | `License.txt` | f13543277f32a6437d4f583200858f0988d3acc9598a6a1a292d710009ec21ef |

The 123-bus master also redirects to `IEEELineCodes.DSS` (line impedances), which is not fetched: switchsheet only
needs connectivity, and the missing file is part of the mapping report.

**Synthetic (everything else):** the Coldharbour / Eastfield / Southmoor networks, the 20k-node region, schedules,
planners, the outage register and exercises are fictional. Truth comes from the generator's network model (graph
traversal plus the four rules as Hamza's notes state them); the s4 truth comes from a minimal OpenDSS reader over the
real files (circuit bus1 as source, lines and transformer windings as connections, one customer per Load).

Regenerate: `python3 -I gen/build_all.py` (about a second).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/networks/coldharbour_11kv.net`, `samples/notes/network_format.txt` | Coldharbour + Eastfield 11 kV: 8 feeders, open points, 8,430 customers | s1-s9 | generated | own (CC0) | 8 KB | build_coldharbour() |
| `samples/schedules/2025-06/SS-0611-01_F2_cable_joint.sch`, `samples/notes/schedule_format.txt` | clean schedule with a backfeed first | s2, s3, s5 | generated | CC0 | 1 KB | sched_text() |
| `samples/schedules/2025-06/SS-0612-*.sch`, `SS-0613-*.sch`, `samples/notes/safety_rules.txt` | four schedules, one breach each | s3, s5, s8 | generated | CC0 | 2 KB | main() |
| `samples/opendss/*` | IEEE 13, 34 and 123-bus feeders + licence | s4 | OpenDSS test repo (see above) | BSD-3-Clause style | 52 KB | fetched |
| `samples/notes/opendss_mapping.txt` | Hamza's mapping rules | s4 | generated | CC0 | <1 KB | DSS_NOTE |
| `samples/register/planned_outages_2025-06.csv`, `samples/schedules/2025-06/SS-0614-02*.sch`, `SS-0621-0{1,2}*.sch` | outage PO-118 in place; two schedules on one day | s6 | generated | CC0 | 2 KB | main() |
| `samples/networks/coldharbour_11kv_2025-07.net`, `samples/schedules/2025-07/*`, `samples/notes/source_identity.txt` | Southmoor: two transformers on one switchboard; interconnector | s7 | generated | CC0 | 13 KB | build_coldharbour(extra_sub3) |
| `samples/notes/adms_generator.txt` | the control room's ADMS takes over generated schedules | s8 | generated | CC0 | <1 KB | ADMS_NOTE |
| `samples/training/*` | exercise EX-01, model answer, two trainee answers | s9 | generated | CC0 | 2 KB | main() |
| `samples/networks/region_20k.net`, `samples/schedules/2025-08-week33/*` | 20,550-node region, 30 schedules (17 with a breach) | s10 | generated | CC0 | 2.4 MB | build_big() |
| `check_inputs/bad_network.net`, `check_inputs/bad_schedule.sch` | malformed inputs; never staged | s1, s2 | generated | CC0 | <1 KB | main() |
| `truth/switchsheet.json` | customers off, dead nodes, rule hits per schedule and step, OpenDSS counts, cross-schedule hits, scores | all | generator | — | 10 KB | main() |

Totals: 2.6 MB committed (largest file 2.4 MB).
