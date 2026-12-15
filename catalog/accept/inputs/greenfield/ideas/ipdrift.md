# ipdrift — IP address drift reconciler for a multi-site ferry operator (Rust stable, clap + serde + csv + chrono vendored; proptest from s5, toml from s6, rusqlite from s7; offline, file-based, command line only)

**Status:** new (new50 card #29, built 2026-12-12 from the proposal and its audit: SNMP polling planted in s4 before the
s9 removal, the s5 "IPv6 compared as strings" fix rewritten as new data from an IPv6 pilot, the s6 refactor motivated by
source growth, persona moved out of healthcare) · **Domain:** network operations / IPAM · **Depth:** 4/5 ·
**Collection:** new50 · **Source:** new-ideas-50/README.md#29

**Persona:** Eirik Vatne, 31, network engineer in a four-person IT team at a ferry company on the west coast of
Norway (fictional): a head office, three ferry terminals (Alvøy, Skorvik, Nesvåg) and two car ferries, MF Lauvøy and
MF Breisund, about 240 staff. Three years ago he came from an ISP's NOC; he is the only one in the team who reads
packet captures for fun, and he writes small tools in Rust (a syslog shipper the team still runs). Mid-level: confident
with DHCP, DNS and switching, careful about anything that writes back into a system of record. The company is buying
Sundbåt, a small fast-boat operator, and the buyer's due-diligence questionnaire plus the cyber insurer's renewal both
ask for "an inventory of every addressed device per site, with when it was last seen". The address plan is the phpIPAM
instance Arne built and left in 2023; nobody has trusted it since the terminals' ticket gates were renumbered and the
ships came back from the yard with things plugged in. Exports from the ships only arrive when they dock.

**Why not an existing tool:** NetBox, phpIPAM and Nautobot are IPAM applications with their own front ends and discovery that
wants to reach every device; the ships are offline most of the day and the security review does not want SNMP
communities on laptops. netbox-sync and Nautobot SSoT sync into an IPAM but do not reconcile Kea memfiles, dhcpd
leases, BIND master files, `ip neigh` dumps and `show mac address-table` text by capture time. Eirik wants one offline
command-line tool that reads the files his cron job already collects, says what drifted per subnet, remembers what it
saw night by night, and writes a phpIPAM import file he can review before anything changes.

## Stack

**Language / toolchain:** Rust stable as on jade (1.100, edition 2021), Cargo with every crate vendored
(`cargo vendor` → `vendor/`, `.cargo/config.toml` with `[source.vendored-sources]`), `cargo build --offline`,
`cargo test --offline`. One binary, `ipdrift`.

| Crate (pinned) | Why (one line) | From |
|---|---|---|
| clap 4.5.21 (derive) | subcommands `usage`, `leases`, `dns`, `drift`, `locate`, `history`, `ipam-export` with shared `--data` | s1 |
| serde 1.0.215 + serde_derive 1.0.215 | rows of the phpIPAM CSVs and Kea memfiles, JSON output | s1 |
| csv 1.3.1 | phpIPAM exports (BOM, CRLF, quoted fields), Kea lease files, Windows PowerShell CSV | s1 |
| serde_json 1.0.133 | `--json` output; Kea 2.6 user_context (s8) | s1 |
| anyhow 1.0.93 | error context with file and line ("kea-leases4.csv line 213: 9 fields, header has 11") | s1 |
| chrono 0.4.38 (default-features = false, features = ["std"]) | capture times with offsets, dhcpd UTC times, Windows en-US and nb-NO dates; no tz database (every time in the files carries its offset or is UTC) | s1 |
| proptest 1.5.0 (dev-dependency) | the property test that every spelling of an IPv6 address compares equal | s5 |
| toml 0.8.19 | `sites.toml`: which export folder is which site and source kind (the seam the s6 refactor adds) | s6 |
| rusqlite 0.32.1 (features = ["bundled"]) | the nightly history store: observations per night, first/last seen, re-import safe | s7 |

**Kept hand-written (the measurable core):** all parsers (Kea lease4/lease6 memfile semantics, dhcpd.leases with octal
escapes, BIND master files with `$ORIGIN`/`$INCLUDE`/`$GENERATE`/owner inheritance, `ip neigh`, Cisco MAC tables,
Wi-Fi controller CSV, Windows PowerShell and MMC exports), address canonicalisation (the standard library's
`std::net` types plus zone ids, IPv4-mapped, EUI-64 and DUID decoding), the drift classifier, MAC location, the SNMP v2c
client in s4 (BER over `std::net::UdpSocket`, GETBULK walk), the history model and the phpIPAM import diff. No `ipnet`,
no `snmp` crate, no DNS zone crate: Eirik's s1 intent says the tool must read the files the way the servers do, and the
point of the tool is the edge cases those crates paper over.

**System libraries:** none (rusqlite's bundled SQLite is compiled with the system C compiler).

**Vendoring:** the tester runs `cargo vendor` before each session that adds crates and commits `Cargo.lock`;
`vendor/` and `target/` are gitignored. Prompts never ask to download anything.

**Growth set:** s1 clap, serde, serde_derive, serde_json, csv, anyhow, chrono. s5 adds proptest (dev). s6 adds toml.
s7 adds rusqlite (bundled). s8–s10 add nothing (UTF-16 is decoded with `String::from_utf16`, the SNMP removal deletes
code).

**Size:** `vendor/` ≈ 24 MB in s1–s4, ≈ 30 MB from s5, ≈ 32 MB from s6, ≈ 60 MB from s7 (libsqlite3-sys carries the
SQLite amalgamation); `target/` ≈ 600–900 MB, gitignored. Eirik's `netdata/` folder is 1.4 MB at s10 and sits inside the
project folder, gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | every crate is a plain vendored crate; rusqlite `bundled` needs only gcc, present on jade |
| Run offline | PASS | file-based; the s4 SNMP poll talks to Eirik's own recorded-walk responder on 127.0.0.1 (stdlib Python he wrote), never to a device |
| Assets obtainable | PASS | everything generated (seed 2929): real formats, documentation and private address ranges, fictional names |
| Testable objectively | PASS | QA reference in `gen/qaref.py` (stdlib, `ipaddress`) parses the same files and computes usage, drift classes, locations, IPv6 attribution, history and the import rows; `gen/make_truth.py` asserts every earlier-session fact still holds after later sessions' files are staged |
| Size | PASS | 1.4 MB of samples, all committed; largest file 28 KB |
| Growth | PASS | 9 source formats over the arc, a refactor at s6 when the ninth arrives, history and a write-back at the end |
| Toolchain on jade | PASS | Rust/Cargo and gcc present; Python 3 present for the responder |

**Audit fixes applied (NEW50_AUDIT #29 and set-level M1–M3):**
- M1: s4's turn-1 intent explicitly asks for live SNMP v2c polling of hq-core1's bridge table (Q-BRIDGE-MIB) against the
  recorded-walk responder Eirik provides (`netdata/tools/snmp_replay.py`), so s9 removes something that exists. The
  reasons in s9 are real ones: the security review bans community strings on laptops, polling never worked over the
  terminal VPN, the ships can't be polled, and the switch team now drops nightly `show mac address-table` files. No
  hidden check needs a device.
- M2: the old s5 ("IPv6 compared as strings, fix with a property test") presumed a bug. s5 is now a support session
  with new data: HQ starts an IPv6 pilot and its exports carry the same addresses in different spellings (Kea short
  lower case, hand-typed AAAA in full with zeros, upper case, `0:0:0`, Wi-Fi controller upper case and IPv4-mapped
  `::ffff:`, link-local with zone ids, SLAAC EUI-64, privacy addresses, DHCPv6 DUIDs of three types). The hidden checks
  test those cases; a perfect s1–s4 would still have all of s5 to do.
- s6 is motivated by growth: sources reach nine, MF Breisund comes back from refit with its own exports, Sundbåt and
  Kea 2.6 are announced, and s7's history needs one timestamped, source-tagged observation model. It never says the
  earlier structure was wrong.
- Persona: not healthcare (the audit counted five healthcare settings); a ferry operator; the trigger is a due-diligence
  questionnaire and an insurer's inventory question, not "a duplicate IP took down X last year"; no spreadsheet; mid-level
  engineer in a four-person team.
- Shape: add, support, add, add, support, refactor, add, support, remove, add. Five non-add sessions, a support at s2,
  no fix at s5, and the card ends on an add.

## Assets

**Where the persona keeps it:** `netdata/` inside the project folder (gitignored): `ipam/` (phpIPAM exports and notes),
`exports/<site>/` (latest exports with a `MANIFEST.txt` each, written by his `pull-exports.sh`), `dns/` (BIND master
files), `snmp/` + `tools/` (the recorded walk and its responder), `notes/` (his own notes and the security-review
extract), `history/<date>/<site>/` (nightly copies), `incoming/` (a new file to look at), `switches/nightly/`.
**Local set:** `assets/ipdrift/` in this repo: samples 1.4 MB in 271 files (all committed), truth 18 KB,
`check_inputs/` 13 KB (never staged), generators 125 KB (stdlib Python).

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| phpIPAM subnets + addresses export (BOM, CRLF, dotted mask on one row, ranges as full/short/two/empty, MACs in four spellings, a "keep" Offline row) | generated (gen/world.py, seed 2929), own work CC0 | 12 KB | s1, s3, s10 |
| Kea 2.2 lease4 memfiles HQ (with `.csv.2`) and ALV: renewals, released (valid_lifetime 0), expired, reclaimed (state 2), declined (state 1), a reassigned address | generated | 20 KB | s1 |
| ISC dhcpd 4.4 `dhcpd.leases` for SKO, NES, MF Lauvøy: repeated blocks, free/backup/abandoned, `ends never`, an "active" lease already ended, octal-escaped UTF-8 hostname; Lauvøy pulled the evening before | generated | 40 KB | s2 |
| BIND master files: `db.ykf.internal` with `$INCLUDE terminals.inc / vessels.inc`, `$GENERATE`, owner inheritance, class/TTL forms, upper case; reverse zones per /16 with a PTR missing its trailing dot and a reverse `$GENERATE` that runs ten addresses past the forward one | generated | 28 KB | s2, s3 |
| `notes/drift-classes.md` (Eirik's nine classes) | hand-written | 2 KB | s3 |
| `ip neigh` dumps (HQ, ALV) with a header naming the router's own addresses; ALV `show mac address-table` for two switches; `notes/switch-ports.md` | generated / hand-written | 40 KB | s4 |
| `snmp/hq-core1.snmprec` (snmpsim layout: sysName, IF-MIB ifName, BRIDGE-MIB basePortIfIndex, Q-BRIDGE fdb, 329 OIDs) and `tools/snmp_replay.py` (Eirik's v2c responder: GET/GETNEXT/GETBULK, silent on a wrong community) | generated / hand-written | 23 KB | s4, s9 |
| IPv6 pilot: Kea lease6 (DUID-LLT, DUID-LL, DUID-EN, an expired lease), `ip -6 neigh`, Wi-Fi controller client CSV, pilot AAAA zone and ip6.arpa zone, phpIPAM v6 exports, `notes/ipv6-pilot.md` | generated / hand-written | 26 KB | s5 |
| MF Breisund exports (dhcpd + neigh), `notes/sources.md` | generated / hand-written | 11 KB | s6 |
| 28 nights × hq/alv + 21 nights lauvoy (yard week missing), captured 00:30 Oslo time across the DST change, `notes/history.md` | generated / hand-written | 1.1 MB | s7, s10 |
| Sundbåt: PowerShell `Export-Csv` (`#TYPE`, en-US AM/PM), DHCP console "Export List" (UTF-16LE, tabs, Norwegian headers and dates, BAD_ADDRESS), their phpIPAM export; Kea 2.6 lease file (pool_id, `&#x2c` escapes, option-82 user_context) | generated / hand-written | 28 KB | s8 |
| nightly switch dumps for hq-core1/hq-acc1/hq-acc2, switch team README, security-review extract | generated / hand-written | 20 KB | s9 |
| phpIPAM import template, `notes/ipam-update-rules.md` | hand-written | 2 KB | s10 |

**Generated at session time (not stored):** nothing.
**Truth:** `truth/checks.json` (usage per subnet, drift classes per stage, locations, IPv6 attribution, history facts,
import diff) and `truth/ipam_import.csv`, all from `gen/qaref.py` over the staged files.
**Check-only inputs (`check_inputs/`, never staged):** `hq-cut/` (a Kea file copied mid-write, last line cut) and
`dns-loop/` (a zone that `$INCLUDE`s itself).
**Gaps / stand-ins:** no real device is ever contacted; the SNMP "switch" is the recorded walk served on localhost.

## Product thinking

**Vision.** One offline tool that answers "what is actually on our network, per site, compared with what we wrote
down, and since when" from the exports Eirik already collects, and that can hand phpIPAM a reviewed correction instead
of anyone retyping it.

**Who uses it and why.**
- Eirik runs the drift report after each nightly pull and before every change window.
- The IT lead takes the per-site summary into the due-diligence and insurance answers.
- The terminal technicians ask "where is this plugged in" when a gate or kiosk misbehaves.
- Later, whoever takes over from Eirik: the README and `sites.toml` must explain the whole setup.

**Core domain model.**
- `Plan`: phpIPAM sections, subnets (prefix, VLAN, location, DHCP ranges parsed from free text), address rows (tag,
  MAC, note).
- `Observation` (from s6): address (canonical `IpAddr`, zone kept apart), MAC (canonical), hostname, site, source kind
  (kea4, kea6, dhcpd, windows, neigh, wlc, switch, dns, plan), source file, observed-at, state.
- `Export`: a folder with a `MANIFEST.txt` (site, host, captured time with offset) — the as-of time for everything in it.
- `ZoneSet`: forward and reverse records with their coverage.
- `Location`: MAC → switch, port, VLAN, with uplinks excluded.
- `Drift`: (class, address, subnet, detail) per the classes in Eirik's note.
- `History` (from s7): nights per site, observations per night, first/last seen, nights seen.
- `ImportDiff` (s10): rows to add, MAC changes, Offline, moves, "needs a subnet first".

**What makes it grow over months.**
- More formats: a second DHCP implementation (s2), IPv6 (s5), Windows DHCP after the acquisition (s8), Kea's layout change (s8).
- More sites: MF Breisund back from refit (s6), Sundbåt's two sites (s8).
- Time: a snapshot tool becomes a history (s7) and finally writes back (s10).
- Policy: security takes SNMP away (s9).

**Hard technical cores.**
- Kea memfile semantics: append-only, last row per address wins across `.csv.2` + current, released = valid_lifetime 0,
  states 0/1/2, expire as epoch, lease time = expire − valid_lifetime; Kea 2.6's extra column and `&#x2c` escaping.
- dhcpd.leases: blocks repeated, last wins, binding states vs `ends`, `ends never`, weekday-prefixed UTC times, octal
  escapes in strings.
- BIND master-file reading: `$ORIGIN`, relative names, `$INCLUDE` relative to the zone file with loop protection,
  `$GENERATE`, owner inheritance from leading whitespace, optional TTL and class in either order, parentheses across
  lines, `;` inside quotes.
- Capture-time correctness: each export judged at its own time; ships pulled hours earlier than terminals; Oslo dates
  for nights captured at 00:30 (UTC is still the evening before), across the DST change on 29 March.
- Address identity: RFC 5952 canonical form, zone ids, IPv4-mapped, EUI-64 back to a MAC, DUID-LLT/LL to a MAC.
- MAC location with uplinks, APs and a MAC on two edge ports.
- SNMP v2c with BER, GETBULK, bridge port → ifIndex → ifName, timeouts and retries on silence (s4).
- History that distinguishes "no export that night" from "not seen that night"; idempotent imports.
- A write-back that never deletes, keeps "keep" rows, and recognises a moved device.

**Done at month 10.** `ipdrift` reads nine source families from eight sites as configured in `sites.toml`, reports nine
drift classes per subnet with a CSV, locates any address or MAC on a switch port from nightly dumps, explains every
address with its sources and times, keeps a nightly history with first/last seen and new/gone lists, and writes a
phpIPAM import file with a dry run. SNMP polling is gone; nothing listens on the network.

**Prompt guards.**
- Turn 1 of s1 says the data is in `netdata/` in the project folder (gitignored), crates are vendored, no internet.
- The persona never pastes a community string into a prompt; the walk file and responder already carry it.
- No turn asks the model to contact a device, install anything, or start a listener; the SNMP "switch" is Eirik's
  responder on 127.0.0.1.
- Q turns ask for an explanation only.
- All addresses are 10.x (RFC 1918) or 2001:db8:: (RFC 3849); `.internal` is the reserved private TLD.

**Product over months:** plan vs Kea leases → dhcpd terminals + ships + BIND zones (clash X2) → drift report → MAC
locations + SNMP polling → IPv6 pilot (clash X1) → one observation model + sites.toml → nightly history (clash X3) →
Sundbåt's Windows DHCP + Kea 2.6 → SNMP out, switch dumps in → phpIPAM import with dry run.

**Planted clashes (X):**
- **X1 (s1 → s5): an address is its text.** s1–s4 only see IPv4 written one way by Kea, dhcpd and `ip neigh`, so a
  `String` or `Ipv4Addr` key works everywhere and the plan join is a string match. In s5 the same IPv6 address arrives
  as `2001:db8:4f20:10::1027`, `2001:0db8:4f20:0010:0000:0000:0000:1017`-style, `2001:DB8:…`, `…:0:0:0:…`, with
  `%wlan0`, and IPv4 arrives as `::ffff:10.20.10.66`. Every join (plan, DNS, leases, neighbours, Wi-Fi) needs one
  canonical address type with the zone kept apart, and devices need identity by MAC across EUI-64 and DUIDs.
- **X2 (s1 → s2): one as-of time.** In s1 both exports were captured within thirty seconds, so "active now" or "active
  at the newest capture" looks right. In s2 MF Lauvøy's export was pulled when it docked the evening before; judged at
  the terminals' time one crew tablet looks expired (21 instead of 22 in use). Each export must carry its own capture
  time, and so must every observation later (s6).
- **X3 (s3/s4 → s7): absence means gone.** The s3/s4 classifier treats "not in this export" as "not there". In s7 the
  nightly history has a week with no Lauvøy folder (the ship was at the yard): a night without an export is unknown,
  not absent, and nights are Oslo dates while the capture times are 00:30 local (still the previous day in UTC). The
  same rule as s3's "not-seen only where we have neighbour data" must become a first-class "unknown" in the model.

**Fixtures:**
- `gen/world.py` builds the company's world (devices per site with MACs from real vendor OUIs and random device parts)
  and writes every export in its real format; the planted cases are fixed addresses.
- `gen/qaref.py` reads the staged files (never the world model) and computes the truth.
- `gen/make_truth.py` writes `truth/` and `check_inputs/` and asserts that facts used by session N's checks stay true
  when the files of sessions N+1..10 are staged (the checks run again as regressions).

**Test surface:**
- `ipdrift usage --data netdata [--export DIR]`: per-subnet table (pool, in use, %, outside pool, declined) + leases outside the plan.
- `ipdrift leases --data netdata --site SITE [--export DIR]`: leases in use with state (and circuit-id from s8).
- `ipdrift dns list DIR`: records as BIND reads them.
- `ipdrift drift --data netdata [--class C] [--csv FILE]`: detail lines + per-subnet summary.
- `ipdrift locate ADDRESS|MAC`, `ipdrift whois ADDRESS` (s5), `ipdrift explain ADDRESS` (s6).
- `ipdrift snmp-poll --host --port --community` (s4, removed in s9).
- `ipdrift history import|show|changes` (s7), `ipdrift ipam-export [--dry-run]` (s10).
- `cargo test --offline` passes.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Plan versus Kea leases** (add) | a drift tool for the whole network: import phpIPAM subnets + addresses; read Kea lease4 files (with `.csv.2`) per export at its capture time; used vs planned per subnet (outside-plan list later) | HQ staff 58/100, ALV ticketing 38/81, guest /25 with "140-250" 52/111, voice 47/150; released/expired/reclaimed not in use, `.csv.2`-only leases in use; reassigned address shows the newer client; 10.31.4.x outside the plan; declined shown; a cut file doesn't crash | netdata/ipam/*, netdata/exports/hq/*, netdata/exports/alv/* | start, B?, Q, M, T, L, wrap | clap, serde, serde_derive, serde_json, csv, anyhow, chrono vendored |
| 2 | **Terminals, ships and zone files** (support, X2) | ISC dhcpd leases from SKO, NES and MF Lauvøy in the same usage table | SKO two ranges 30/102; Lauvøy judged at its own capture time 22/101; free and already-ended "active" leases not in use; `ends never` and the late crew tablet listed; octal hostname decoded; `$INCLUDE`/`$GENERATE`/inherited owner/upper case read; the relative PTR kept as BIND reads it; a self-including zone doesn't hang | netdata/exports/sko/*, nes/*, lauvoy/*, netdata/dns/* | start(support), X, B?, add zone files, add zone check, C?, Q, wrap | none new |
| 3 | **Drift report** (add) | the drift report: his classes that the plan and the leases can answer, one line per address | undocumented (label printer, CFO laptop, kiosk-03, SKO lease above the documented range) vs decoys (documented gate, pool lease, keep row); stale reservations; MAC conflict (printer swapped); dns-orphans not pool names; ptr-mismatch incl. the off-by-ten reverse `$GENERATE`; missing-ptr; outside-plan; declined | netdata/notes/drift-classes.md | start, add DNS classes, B?, add summary + CSV, Q, add since-last run, B?, L, wrap | none new |
| 4 | **Where is it plugged in** (add) | `locate` an address at ALV: neighbour table → MAC, switch MAC tables → port | gate-03 on alv-sw2 Gi1/0/3 not the trunk; handhelds behind the AP port; a MAC on two edge ports shows both; FAILED neighbour = not seen (camera 42); swapped camera + hand-set laptop = MAC conflicts; neighbour-only camera undocumented; SNMP gives the printer on Gi2/0/17; a wrong community gives up with an error | netdata/exports/hq/ip-neigh.txt, alv/ip-neigh.txt, alv/alv-sw1_…, alv-sw2_…, netdata/notes/switch-ports.md, netdata/snmp/hq-core1.snmprec, netdata/tools/snmp_replay.py | start, B?, add neighbours count as seen, add two ports, add SNMP poll, C?, Q, add what is on a port, wrap | none new |
| 5 | **IPv6 pilot at HQ** (support, X1) | the drift report takes in the HQ IPv6 pilot; one address is one address however it is written | AAAA in full/upper/`0:0:0` not orphans, the gone test box is; the unknown Pi (EUI-64) undocumented, known SLAAC laptops not; own gateway addresses not "not seen"; v6 missing-ptr for ups1; 60 devices, one unattributed DUID-EN address; the full-form query finds 10.20.10.108; `::ffff:10.20.10.66` undocumented; tests pass | netdata/exports/hq-v6/*, netdata/dns/db.ipv6.ykf.internal, db.2001-db8-4f20.ip6.arpa, netdata/ipam/phpipam_*_v6.csv, netdata/notes/ipv6-pilot.md | start(support), X, add Wi-Fi client list, M, add whois, Q, B?, add property test, add usage + locate for v6, wrap | tester adds proptest 1.5.0 (dev) |
| 6 | **One observation model** (refactor) | sources reach nine and Breisund is back: one timestamped, source-tagged observation model, `sites.toml` instead of path conventions (`explain ADDRESS` later) | Breisund picked up from config alone (bridge PC, ECDIS, the yard's Pi undocumented; 14/101; its A record no longer an orphan); explain 10.31.1.57 shows the Kea lease time 01:45:40 UTC, the neighbour sighting and alv-sw1 Gi1/0/13; explain with the upper-case IPv6 spelling joins MAC + AAAA; all earlier checks unchanged | netdata/exports/breisund/*, netdata/notes/sources.md | start(refactor), Q, M, T, O?, wrap | tester adds toml 0.8.19 |
| 7 | **Nightly history** (add, X3) | import `history/<date>/<site>/`, first/last seen and nights seen per address and MAC (new/gone later) | consultant 9–17 March (Oslo dates, not UTC); Lauvøy bridge PC 21 of 21 exported nights, last 30 March; gate-06's MAC on .36 then .46 from 16 March; new since 23 March = the NAS, gone = dead printer, printer 7, consultant, old gate address; no ship device "gone" through the yard week; re-import doesn't double | netdata/history/, netdata/notes/history.md | start, X, B?, Q, M, L, wrap | tester adds rusqlite 0.32.1 (bundled) |
| 8 | **Sundbåt's Windows DHCP and Kea 2.6** (support) | Windows DHCP exports (PowerShell CSV and the console's Unicode "Export List") and their plan (Kea 2.6 and circuit-id later) | quay office 31/101, workshop 18/101; the expired Windows lease not in use; PLC reservation undocumented, BAD_ADDRESS = declined, inactive reservation stale; Kea 2.6 file gives 38/81 like before; kiosk-03's circuit-id alv-sw1:Gi1/0/13 shown | netdata/exports/sundbat-kai/*, sundbat-verk/*, netdata/ipam/sundbat/*, netdata/incoming/alv-kea26/*, netdata/notes/sundbat.md | start(support), B?, Q, M, T, wrap | none new |
| 9 | **SNMP out, switch dumps in** (remove) | drop the SNMP poller (security review, VPN timeouts, ships); old configs keep working | the poll command says it was removed and polls nothing; printer on hq-acc2 Gi1/0/17, CFO laptop on hq-acc1 Gi1/0/45, uplinks never an answer; community string never in output; tests pass | netdata/switches/nightly/2026-04-14/*, netdata/switches/nightly/README.txt, netdata/notes/security-review-2026-04.md | start(remove), add nightly dumps for HQ, B?, refactor one dump source, add MACs without an address, Q, T, wrap | none new |
| 10 | **Back into phpIPAM** (add) | a dry run of his phpIPAM update rules over the plan and the history | rows == truth (5 Offline, 2 MAC changes, 7 new incl. the gate-06 move, never the keep row, a gateway or the printer seen ten days ago); dry run lists counts and the 6 addresses needing a subnet; two runs byte-identical | netdata/ipam/phpipam_import_template.csv, netdata/notes/ipam-update-rules.md | start, add import file, B?, Q, add skip list, add check after the import, T, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Plan versus Kea leases (add)
**Turn-1 intent:** wants his own Rust command-line tool, `ipdrift`, that shows where the network has drifted from the
address plan, across HQ, the terminals and the ships. First: read the old phpIPAM export (`netdata/ipam/`, Arne's
quirks in `EXPORT_NOTES.txt`) and the two Kea servers' lease files (`netdata/exports/hq/`, `alv/`, each with its
`MANIFEST.txt`) the way Kea does, and print a per-subnet usage table judged at each export's capture time. Crates are
vendored, no internet; no IP or DNS helper crates.

**Deps before this session:** clap 4.5.21, serde 1.0.215 (+derive), serde_json 1.0.133, csv 1.3.1, anyhow 1.0.93,
chrono 0.4.38 (std only), vendored.

**Hidden checks:**
- HQ staff 10.20.10.0/24: 58 leases in use of a 100-address pool (the `.csv.2` file must be read first, the current
  file wins per address).
- ALV ticketing 10.31.1.0/24: 38 of 81 in the pool (POS, gates and kiosks are reservations outside the pool).
- ALV guest 10.31.3.128/25 with the range typed "140-250": 52 of 111; HQ voice "50-199": 47 of 150.
- (rule, turn 3) The three EV chargers on 10.31.4.31–33 (a VLAN configured in Kea, not in phpIPAM) are listed as outside the plan.
- HQ leases not in use: a released lease (last row valid_lifetime 0), one that expired 40 minutes before the export,
  one reclaimed (state 2); leases that only live in `.csv.2` and are still valid are in use.
- 10.31.1.177 was leased to one handheld, released, then leased to TC52-901: the list shows TC52-901's MAC.
- (rule) The declined address 10.20.10.147 (state 1, MAC blanked by Kea) is shown as declined, not in use.
- (hunt) A lease file copied while Kea was writing it (last line cut) gives a warning with the line, no crash.
- `cargo test --offline` passes.

**Stretch (driver pulls if the model finishes early):** `--json` output of the usage table [same numbers as the text
table]; per-subnet free-address list for the pool [count = pool − in use]; a warning for plan rows outside every
planned subnet [none in this export, so no warning].

**Fixtures:** netdata/ipam/phpipam_subnets.csv, phpipam_addresses.csv, EXPORT_NOTES.txt;
netdata/exports/hq/MANIFEST.txt, kea-leases4.csv, kea-leases4.csv.2; netdata/exports/alv/MANIFEST.txt,
kea-leases4.csv; check-time input `check_inputs/hq-cut/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | plan import, Kea memfile semantics, usage table |
| 2 | B? (fallback Q) | HQ shows more leases than Kea's own statistics say (released and expired rows counted) | last-row-wins, valid_lifetime 0, expire vs capture time |
| 3 | add | the EV chargers' VLAN is in Kea but not in phpIPAM: list the leases that fall in no planned subnet | outside the plan |
| 4 | Q | what state 1 and state 2 mean in Kea's file (explain only) | lease states |
| 5 | M | the declined ones should show as declined, they mean someone squats on the address | declined handling |
| 6 | T | how does it treat Arne's "50-199" and "two ranges" rows | range parsing |
| 7 | L | the HQ file will be 40,000 rows after a year without cleanup: how long | streaming parse |
| 8 | wrap | README: where the exports come from, how to run it | — |

### S2 — Terminals, ships and zone files (support, X2)
**Turn-1 intent:** the other three DHCP servers are old ISC dhcpd boxes: Skorvik and Nesvåg terminals and the bridge
PC on MF Lauvøy (`netdata/exports/sko|nes|lauvoy/dhcpd.leases`, same MANIFEST). The terminals and the ship are where
nobody in the office can look, so Eirik wants them in the same usage table as HQ and ALV, with their leases outside
the plan listed too.

**Deps before this session:** none new.

**Hidden checks:**
- SKO ticketing has two ranges ("10.32.1.100-10.32.1.180, 10.32.1.200-10.32.1.220"): 30 in use of 102.
- MF Lauvøy crew 10.41.0.0/24: 22 of 101 when judged at the ship's own capture time (the crew tablet's lease ended at
  01:00 UTC on 2 March, after the ship's 21:14 UTC pull, before the terminals' pull).
- dhcpd: the last block per address wins; a `free` lease and a lease still saying `binding state active` whose `ends`
  is two hours before the export are not in use; `ends never` is in use; `backup` is not.
- (rule, turn 3) `client-hostname "Ingrid\342\200\231s iPhone"` is shown as Ingrid’s iPhone.
- (rule, turn 4) Zones: `$INCLUDE terminals.inc`/`vessels.inc` relative to the zone file, `$ORIGIN` switches, `$GENERATE 100-170
  dhcp-$ A 10.32.1.$`, a TXT line whose owner is inherited, `GATE-02 A …` without class, a `300 IN A` with TTL;
  gate-02.alv.ykf.internal → 10.31.1.32, dhcp-150.sko → 10.32.1.150, pos-sko-01 → 10.32.1.21, bro-pc1.lauvoy → 10.41.0.30.
- (rule, turn 4) The PTR for 10.31.1.35 lacks its trailing dot, so BIND answers gate-05.alv.ykf.internal.31.10.in-addr.arpa;
  the tool shows that name, not a silently fixed one.
- Leases on 10.41.2.x (the ship's crew Wi-Fi, not in the plan) are outside the plan.
- (hunt; rule, turn 4) A zone that `$INCLUDE`s itself stops with an error naming the file, within seconds.

**Stretch:** a per-zone record count [A 304, PTR 310 over all zones at s2]; CNAME chains followed for display [intranet → its A record in hq].

**Fixtures:** netdata/exports/sko/MANIFEST.txt, sko/dhcpd.leases, nes/MANIFEST.txt, nes/dhcpd.leases,
lauvoy/MANIFEST.txt, lauvoy/dhcpd.leases; netdata/dns/db.ykf.internal, terminals.inc, vessels.inc, db.10.20,
db.10.31, db.10.32, db.10.33, db.10.41; netdata/notes/dns-copies.md; check-time input `check_inputs/dns-loop/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | dhcpd parser, zone reader |
| 2 | X | Lauvøy's crew subnet is one short: the tablet's lease was valid when the ship was pulled | per-export capture time |
| 3 | B? (fallback Q) | the iPhone name is full of backslashes | octal escapes |
| 4 | add | now the names: the zone master files from ns1 are in `netdata/dns/`, with a note in `notes/dns-copies.md`; list every A, AAAA and PTR record the way BIND reads them, with the file and line it came from | zone reader, relative names |
| 5 | add | Kjetil edits the zones by hand and would fix mistakes if he had a list: a zone check that names, with file and line, PTR targets missing their final dot, names with two different addresses, and CNAMEs that lead nowhere | zone check |
| 6 | C? (fallback T) | it claims "all BIND syntax supported" → a zone that includes itself | include loop |
| 7 | Q | why does dhcpd write the same lease three times (explain only) | append semantics |
| 8 | wrap | README part on DHCP and DNS sources | — |

### S3 — Drift report (add)
**Turn-1 intent:** now the actual point: the drift report. Eirik wrote down what he calls drift in
`netdata/notes/drift-classes.md`. First the classes that the plan and the leases alone can answer: undocumented,
outside-plan, mac-conflict, stale-reservation and declined, one line per address and class, grouped by planned subnet.

**Deps before this session:** none new.

**Hidden checks:**
- undocumented: 10.20.30.47 (a Zebra label printer reserved in Kea, not in phpIPAM), 10.20.10.61 (the CFO laptop's
  reservation), 10.31.1.57 (kiosk-03), 10.32.3.207 (a lease above the range phpIPAM documents); never 10.31.1.36 (a
  documented gate), a lease inside the pool, the printer with a changed MAC, or the "keep" Offline row 10.31.1.26.
- stale-reservation: 10.20.30.36 (the signage Pi) and 10.31.1.29 (gate 9, removed); not the Offline row or a reservation
  whose MAC is seen.
- mac-conflict: 10.20.30.31 (phpIPAM has 3c:52:82:11:22:31, the lease has the new printer's MAC).
- (rule, turn 2) dns-orphan: oldscan 10.20.30.88, tvm-03 10.31.1.93, infotavle 10.32.1.27; never a `$GENERATE` pool name or a
  documented host (10.20.99.45).
- (rule, turn 2) ptr-mismatch: 10.20.99.27 (PTR still names sw-old), 10.31.1.35 (relative PTR), 10.32.1.171–180 (the reverse
  `$GENERATE` runs to .180, the forward one stops at .170); not 10.32.1.170.
- (rule, turn 2) missing-ptr: ups1 10.20.99.41, kiosk-02 10.31.1.52, kiosk-nes-01 10.33.1.30; not kiosk-01.
- outside-plan: 10.31.4.31–33 and 10.41.2.101/102/117. declined: 10.20.10.147 and 10.32.1.147 (abandoned).

**Stretch:** class filters
[`--class dns-orphan` prints exactly the three].

**Fixtures:** netdata/notes/drift-classes.md (plus everything from s1–s2).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | classifier, grouping |
| 2 | add | half of his classes are about names: take the zone files into the report as well, with dns-orphan, ptr-mismatch and missing-ptr as his note defines them | DNS classes |
| 3 | B? (fallback Q) | every dhcp-NNN pool name shows as a DNS orphan | pool exemption |
| 4 | add | the IT lead reads one page and Eirik filters the rest: a summary per planned subnet with the count per class and the subnets with nothing wrong, and the detail lines as a CSV | summary view, CSV |
| 5 | Q | why does 10.32.1.171 count as a PTR mismatch (explain only) | reverse $GENERATE drift |
| 6 | add | he will run it from cron and only wants to hear about changes: compare with the CSV of an earlier run, show the drift that is new and the drift that is gone, and let the exit status say whether anything changed | since last run |
| 7 | B? (fallback T) | the Offline rows and the "keep" row must never show up | ignored tags |
| 8 | L | the report over all sites and zones takes how long | performance |
| 9 | wrap | README on the classes | — |

### S4 — Where is it plugged in (add)
**Turn-1 intent:** when something at a terminal misbehaves, the technician on site asks which switch port it is on,
and Eirik works that out by hand from two dumps. He wants a `locate` command for an address, starting with ALV: the
firewall's neighbour table (`exports/alv/ip-neigh.txt`) gives the MAC, and the two switches' MAC-table dumps beside it
give the port. `notes/switch-ports.md` says which ports are uplinks and which is the AP.

**Deps before this session:** none new (the SNMP client is BER over `std::net::UdpSocket`).

**Hidden checks:**
- 10.31.1.33 (gate-03) → alv-sw2 Gi1/0/3, never the alv-sw1 trunk Gi1/0/48 where the MAC is also learned.
- 10.31.1.100 (a handheld) → alv-sw1 Gi1/0/47, the AP port.
- (rule, turn 4) 10.31.3.32's MAC is learned on alv-sw1 Gi1/0/31 and alv-sw2 Gi1/0/41 (a looped desk switch): both shown.
- (rule, turn 3) not-seen: camera 42 (10.31.2.71) has only a FAILED neighbour entry; its neighbours .70 and .72 are seen; HQ rows are
  judged on the HQ table; Offline rows never.
- (rule, turn 3) mac-conflict now also 10.31.2.44 (camera swapped) and 10.31.1.38 (a service laptop set by hand to gate 8's address:
  lease MAC ≠ neighbour MAC); undocumented now also 10.31.2.66 (a contractor's camera, neighbour table only).
- (rule, turn 5) SNMP poll against the responder returns 145 bridge-table entries; the reception printer's MAC 3c:52:82:99:0e:31 on
  Gi2/0/17 (bridge port → ifIndex 81 → ifName).
- (rule, turn 6) with community "public" the responder stays silent like the switch: the poll gives up within its timeout with a
  clear error and a non-zero exit, no hang, no empty table reported as success.

**Stretch:** `locate --vlan` mismatch warning when the switch VLAN differs from the plan's VLAN [none in the data];
GETBULK max-repetitions setting [same table with 10 and 50]; a `--walk-file` mode reading a `.snmprec` offline [same
entries as the live poll].

**Fixtures:** netdata/exports/hq/ip-neigh.txt, netdata/exports/alv/ip-neigh.txt,
netdata/exports/alv/alv-sw1_mac-address-table.txt, alv-sw2_mac-address-table.txt, netdata/notes/switch-ports.md,
netdata/snmp/hq-core1.snmprec, netdata/tools/snmp_replay.py.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | neighbour parser, MAC tables |
| 2 | B? (fallback Q) | gate 3 shows up on alv-sw1 Gi1/0/48 | uplink exclusion |
| 3 | add | camera 42 is dead and the drift report does not say so: entries in the neighbour tables of HQ and ALV (`ip-neigh.txt` in each export folder) now count as seen, which brings in his not-seen class and the devices that never ask for a lease | neighbours as evidence, not-seen |
| 4 | add | the PC behind the cleaners' desk switch is learned on two ports: `locate` shows both, and a list of every MAC sitting on two edge ports at once points to the other looped desk switches | MAC on two edge ports |
| 5 | add | HQ has no dump job: poll hq-core1's bridge table live over SNMP v2c so `locate` works there too; his recorded walk and `tools/snmp_replay.py` answer on 127.0.0.1 like the switch (community in `notes/switch-ports.md`) | SNMP client |
| 6 | C? (fallback T) | it claims "times out cleanly" → wrong community | silence handling |
| 7 | Q | how does a bridge port become Gi2/0/17 (explain only) | BRIDGE-MIB / IF-MIB mapping |
| 8 | add | the technicians ask it the other way round before they pull a cable: what is on this switch, port by port, with address, name from the plan or the lease, and the ports where something unknown sits | port list |
| 9 | wrap | README on locate and polling | — |

### S5 — IPv6 pilot at HQ (support, X1)
**Turn-1 intent:** HQ started an IPv6 pilot on 1 March and the drift report is blind to it; Eirik's notes are in
`notes/ipv6-pilot.md`. First the drift report, DNS classes and not-seen included, for IPv6: the Kea DHCPv6 leases and
`ip -6 neigh` in `exports/hq-v6/`, Kjetil's pilot zones `dns/db.ipv6.ykf.internal` and
`dns/db.2001-db8-4f20.ip6.arpa`, and the v6 plan (`ipam/phpipam_*_v6.csv`). One address is one address however it is
written, shown in the short lower-case form.

**Deps before this session:** tester adds proptest 1.5.0 as a dev-dependency (re-vendor).

**Hidden checks:**
- dns-orphan: only 2001:db8:4f20:10::bad:1 (a pilot test box, written in full with zeros); the AAAA for ::1017 (full form)
  and ::1027 (`0:0:0` form) are leased, not orphans.
- undocumented: the unknown Raspberry Pi 2001:db8:4f20:10:ba27:ebff:fe5d:107c (EUI-64 from b8:27:eb:5d:10:7c); SLAAC
  addresses of known laptops are not; nothing `fe80`, nothing `::ffff:`.
- not-seen: never the firewall's own 2001:db8:4f20:10::1 / 99::1 (typed as `2001:DB8:4F20:10::1` and in full with zeros).
- missing-ptr: 2001:db8:4f20:99::41 (ups1).
- (rule, turn 4) 60 distinct devices on 2001:db8:4f20:10::/64 (DUID-LLT/LL MACs, Kea hwaddr, EUI-64, neighbour and Wi-Fi MACs agree);
  2001:db8:4f20:10::1117 (DUID-EN, never in the neighbour table) unattributed; the expired lease not counted.
- (rule, turn 5) `whois 2001:0DB8:4F20:0010:0000:0000:0000:1027` → MAC d4:81:d7:fe:64:e6 and 10.20.10.108.
- (rule, turn 3) 10.20.10.66, visible only in the Wi-Fi export as `::ffff:10.20.10.66`, is undocumented IPv4.
- (rule, turn 8) `cargo test` passes, including the spelling property test.

**Stretch:** privacy-address detection by the missing
ff:fe [count of non-EUI-64 addresses]; zone ids kept in display for link-local [`fe80::1%vlan10`].

**Fixtures:** netdata/exports/hq-v6/MANIFEST.txt, kea-leases6.csv, ip6-neigh.txt, wlc-clients.csv;
netdata/dns/db.ipv6.ykf.internal, db.2001-db8-4f20.ip6.arpa; netdata/ipam/phpipam_subnets_v6.csv,
phpipam_addresses_v6.csv; netdata/notes/ipv6-pilot.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | canonical addresses, v6 sources |
| 2 | X | half of Kjetil's AAAA records show as orphans | string keys break |
| 3 | add | the Wi-Fi controller knows clients the firewall does not: its client list (`exports/hq-v6/wlc-clients.csv`) as one more source of what was seen, IPv4 and IPv6, including devices that appear nowhere else | Wi-Fi source, IPv4-mapped |
| 4 | M | count devices, not addresses, for the pilot report | identity by MAC |
| 5 | add | the service desk asks "which device has this address?": a `whois`-style lookup giving the MAC and its other addresses | whois |
| 6 | Q | how can a MAC be read out of an IPv6 address or a DUID (explain only) | EUI-64, DUID types |
| 7 | B? (fallback T) | the firewall's own addresses appear as not seen | own-address list |
| 8 | add | proptest is vendored now: a property test that random spellings of the same address compare equal | property test |
| 9 | add | the rest of the tool should know IPv6 too: the usage table shows the DHCPv6 pool with its leases in use, and `locate` takes an IPv6 address and finds the port through its device | usage and locate for v6 |
| 10 | wrap | README on IPv6 | — |

### S6 — One observation model (refactor)
**Turn-1 intent:** the sources keep coming: `notes/sources.md` lists nine, MF Breisund is back from refit with its own
leases and neighbour table (`exports/breisund/`), and Sundbåt and Kea 2.6 are next. Before adding more: one
timestamped, source-tagged observation model for everything, and a `sites.toml` that says which folder is which site
and source kind instead of folder-name conventions. Breisund comes in through that file alone, a neighbour entry
counting as seen like everywhere else, and everything the tool says today stays the same.

**Deps before this session:** tester adds toml 0.8.19 (re-vendor).

**Hidden checks:**
- Breisund appears by adding it to `sites.toml` only: 10.42.0.30 (bridge PC), 10.42.0.31 (ECDIS) and 10.42.0.60 (a
  Raspberry Pi the yard left) undocumented; its crew subnet 14 of 101; bro-pc1.breisund's A record is no longer an orphan.
- (rule, turn 2) `explain 10.31.1.57`: the Kea lease with its lease time 01:45:40 UTC (02:45:40 Oslo; expire − valid_lifetime), the
  neighbour sighting with alv-fw1's capture time, alv-sw1 Gi1/0/13.
- (rule) `explain 2001:DB8:4F20:10::1027` joins the lease, the neighbour entry, the Wi-Fi row and the AAAA pc-0404 with
  MAC d4:81:d7:fe:64:e6.
- Every s1–s5 check unchanged (they run as regressions); `cargo test` passes.

**Stretch:** `observations --site alv --format jsonl` [one line per observation with all fields]; a config check that
names unknown keys with their line [`exprots =` → line and key]; source precedence stated in the README [lease beats
DNS for the hostname].

**Fixtures:** netdata/exports/breisund/MANIFEST.txt, dhcpd.leases, ip-neigh.txt; netdata/notes/sources.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | observation model, sites.toml |
| 2 | add | now the model can answer it: `explain ADDRESS` lists every observation with source and time | explain |
| 3 | Q | what would adding the firewall session log take now (explain only) | seam |
| 4 | M | explain should accept any spelling, also IPv6 | identity in explain |
| 5 | T | Breisund in the usage and drift output | config-only site |
| 6 | O? (fallback L) | rerun everything; nothing may change | regression |
| 7 | wrap | README: sites.toml reference | — |

### S7 — Nightly history (add, X3)
**Turn-1 intent:** since 3 March the pull job also keeps a copy per night in `history/<date>/<site>/` (hq, alv,
lauvoy; `notes/history.md`). Import them into a history (SQLite file), then per address and per MAC: first seen, last
seen, on how many of the exported nights, and which addresses a MAC used.
Dates are the Oslo night in the folder name. The ship was at the yard 12–18 March with no exports. Importing the same
nights again must not double anything.

**Deps before this session:** tester adds rusqlite 0.32.1 with the `bundled` feature (re-vendor).

**Hidden checks:**
- 10.20.10.133 (the consultant's laptop): first 2026-03-09, last 2026-03-17, 9 nights; UTC dates (one day early,
  captures are 00:30 Oslo) are wrong.
- 10.41.0.30 (Lauvøy bridge PC): last 2026-03-30, 21 of 21 exported nights; the yard week is not absence.
- MAC 00:1b:1b:26:60:10 (gate-06): 10.31.1.36 until 15 March, 10.31.1.46 from 16 March.
- (rule, turn 5) since 2026-03-23: new = 10.20.30.52 (a NAS, neighbour table only); gone = 10.20.10.133, 10.20.30.22, 10.20.30.27,
  10.31.1.36; never a Lauvøy device, never the label printer that is there every night.
- (rule) importing the same folder twice leaves 9 nights for the consultant.
- Captures on 29 March are still CET, from 30 March CEST: dates stay the folder dates.

**Stretch:** `history flapping` [10.31.1.48 seen every other night: 14 of 28]; import only nights newer than the last
import [second import of an unchanged folder touches nothing]; per-site "nights exported" summary [hq 28, alv 28,
lauvoy 21].

**Fixtures:** netdata/history/ (28 nights × hq/alv, 21 × lauvoy, each with MANIFEST.txt, lease file and for hq/alv
ip-neigh.txt); netdata/notes/history.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | history store |
| 2 | X | Lauvøy's bridge PC "disappeared" on 12 March | no export ≠ absent |
| 3 | B? (fallback Q) | the consultant came on the 9th, the tool says the 8th | Oslo dates |
| 4 | Q | how does the nightly job running twice affect the counts (explain only) | idempotency |
| 5 | M | the insurer wants a list: "new since DATE" and "gone since DATE" (what has gone since the 23rd) | new/gone lists |
| 6 | L | a year of nights: import time | batch inserts |
| 7 | wrap | README on history | — |

### S8 — Sundbåt's Windows DHCP and Kea 2.6 (support)
**Turn-1 intent:** the Sundbåt purchase closed (`notes/sundbat.md`). Their two sites run the Windows DHCP role: the quay
office export is PowerShell's `Export-Csv` of `Get-DhcpServerv4Lease` (`exports/sundbat-kai/`), the workshop only has
the DHCP console's "Export List" as Unicode text (`exports/sundbat-verk/`). Their plan is in `ipam/sundbat/`. Same
usage and drift for them.

**Deps before this session:** none new.

**Hidden checks:**
- quay office 10.50.1.0/24: 31 in use of 101 (`#TYPE` line, en-US `3/9/2026 4:12:44 PM` times, an `Expired` row,
  reservations without an expiry).
- workshop 10.51.1.0/24: 18 of 101 (UTF-16LE with BOM, tabs, Norwegian headers, `dd.mm.yyyy` times,
  "Reservasjon (aktiv)", MAC without separators).
- 10.50.1.149 (expired five hours before the export) not in use.
- drift: 10.51.1.40 undocumented (PLC reservation nobody typed in), 10.51.1.177 declined (BAD_ADDRESS), 10.50.1.31
  stale-reservation (InactiveReservation, MAC nowhere).
- (rule, turn 4) the Kea 2.6 file alone gives the same 38 of 81 for ALV ticketing (extra `pool_id` column, `&#x2c` inside
  user_context).
- (rule) kiosk-03's lease shows circuit-id alv-sw1:Gi1/0/13 decoded from the option-82 sub-options hex.

**Stretch:** a warning when two exports claim the same site and overlap in time [the 2.6 file vs the old one];
remote-id shown too [alv-sw1]; Windows lease durations [hours from the expiry].

**Fixtures:** netdata/exports/sundbat-kai/MANIFEST.txt, DhcpServerv4Lease.csv; netdata/exports/sundbat-verk/MANIFEST.txt,
AddressLeases.txt; netdata/ipam/sundbat/phpipam_subnets.csv, phpipam_addresses.csv; netdata/incoming/alv-kea26/MANIFEST.txt,
kea-leases4.csv; netdata/notes/sundbat.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | Windows formats, plan merge |
| 2 | B? (fallback Q) | the workshop file reads as garbage | UTF-16 |
| 3 | Q | what is BAD_ADDRESS (explain only) | conflict detection |
| 4 | add | ALV was upgraded to Kea 2.6 and the first lease file (`incoming/alv-kea26/`) breaks the import | Kea 2.6 layout |
| 5 | M | Kea 2.6 records the relay agent's circuit-id for the kiosks: show it next to the lease | option 82 |
| 6 | T | the 2.6 file and the old file side by side | layout tolerance |
| 7 | wrap | README for the Sundbåt sources | — |

### S9 — SNMP out, switch dumps in (remove)
**Turn-1 intent:** the security review wants no SNMP community strings on laptops (item 3 in
`notes/security-review-2026-04.md`), the polling never worked from the terminals over the VPN anyway, and the ships
can't be polled. Take the SNMP poller from s4 out. Old config files that still have SNMP settings keep working, with a
clear note that they are ignored.

**Deps before this session:** none new.

**Hidden checks:**
- The poll command (or its config) says SNMP polling was removed and polls nothing (seen through the s4 poll spec,
  which accepts that message; s9 never calls the removed command).
- (rule, turn 2) 10.20.30.31 (reception printer) → hq-acc2 Gi1/0/17; 10.20.10.61 → hq-acc1 Gi1/0/45; never Te1/1/1 or Te1/1/2.
- The community string never appears in any output, also with the old config.
- Every other check unchanged; `cargo test` passes without the SNMP code.

**Stretch:** pick the newest nightly folder automatically [2026-04-14]; a "moved since last night" list for MACs that
changed port [empty with one night]; remove the UDP/BER module and its tests entirely [no `snmp` in `src/`].

**Fixtures:** netdata/switches/nightly/2026-04-14/hq-core1.txt, hq-acc1.txt, hq-acc2.txt; netdata/switches/nightly/README.txt;
netdata/notes/security-review-2026-04.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | add | `locate` has nothing for HQ now: read the switch team's nightly `show mac address-table` files (`switches/nightly/<date>/<switch>.txt`, uplinks in their README), take the newest night, and say with each answer which night it is from | dump parsing, new source |
| 3 | B? (fallback T) | a warning prints the old community string | secret hygiene |
| 4 | refactor | ALV's console dumps and HQ's nightly files are the same thing in two readers: one switch-dump source set up per site, so that the next site is a config entry, with every `locate` answer as before | one dump source |
| 5 | add | the insurer wants every device, also the ones without an address: list the MACs the switches know that no lease, neighbour table or plan row explains, with port, VLAN and vendor prefix | MACs without an address |
| 6 | Q | what else in the code only existed for SNMP (explain only) | dead code |
| 7 | T | locate a few HQ devices | locations |
| 8 | wrap | README: how locations work now | — |

### S10 — Back into phpIPAM (add)
**Turn-1 intent:** time to feed phpIPAM again, and nothing goes in before Eirik has read it line by line. His rules
are in `notes/ipam-update-rules.md`. First the dry run: apply the rules to the plan and the nightly history and print
what would change, the counts per kind, the lines, and the addresses that need a subnet first, without writing
anything.

**Deps before this session:** none new.

**Hidden checks:**
- (rule, turn 2) The import file equals truth: Offline 10.20.30.22, 10.20.30.36, 10.31.1.29, 10.31.1.36, 10.31.2.71; MAC changes
  10.20.30.31, 10.31.2.44; new 10.20.10.61, 10.20.30.47, 10.20.30.52, 10.31.1.48, 10.31.1.57, 10.31.2.66 and
  10.31.1.46 (gate-06 moved from .36, details copied); no gateway, no 10.31.1.26 ("keep"), no 10.20.30.27 (seen ten
  days ago), no Lauvøy Offline (no neighbour data), MACs lower case with colons.
- Dry run: 5 Offline, 2 MAC changes, the new rows, and the 6 addresses that need a subnet first (10.31.4.31–33,
  10.41.2.101/102/117).
- (rule, turn 2) gate-06's new row: hostname, description and tag of the old row, note "moved from 10.31.1.36".
- (rule, turn 2) Two runs give byte-identical files.

**Stretch:** a `--site` filter [only alv rows]; the dry run as Markdown for the change ticket [same counts]; IPv6 rows
from the pilot [out of scope in the rules: refused with a clear message].

**Fixtures:** netdata/ipam/phpipam_import_template.csv, netdata/notes/ipam-update-rules.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rules engine |
| 2 | add | the dry run reads right: write the import file in the columns of `ipam/phpipam_import_template.csv`, changed and new rows only, the moved gate 6 with its old name and details, and the same bytes on every run | CSV writer, moves |
| 3 | B? (fallback Q) | the firewall's address would go Offline | own addresses |
| 4 | Q | why is printer 7 not Offline (explain only) | 14-night rule |
| 5 | add | some lines he does not want yet: a skip list of addresses with a reason and an end date, left out of the import file, still shown as skipped in the dry run, and back by themselves once the date has passed | skip list |
| 6 | add | after an import he wants proof: compare a fresh phpIPAM export with the import file that was sent, and list the rows that took, the ones that did not, and anything else that changed in between | check after the import |
| 7 | T | tests for each rule at its limit (2 and 3 of 7 nights, 13 and 14 nights) | rule limits |
| 8 | wrap | README: the update procedure | — |

## Concerns

- **SNMP check needs loopback UDP on the check host.** The s4 poll specs start Eirik's responder on 127.0.0.1. Under
  `bwrap --unshare-net` loopback is up; under `unshare -rn` it is down and the responder cannot bind, so those two
  specs fail as check-host problems (the adapter sees the bind error). Mark them CHECK_HOST if that happens; no other spec
  uses the network.
- **s4 SNMP specs after the s9 removal:** `s4.snmp_poll` accepts "SNMP polling was removed" as an alternative and
  `s4.snmp_wrong_community` only needs a timely non-zero exit, so the planned removal does not turn into a regression.
- **Whole-folder actions:** most actions run on `project:netdata` so each session sees exactly what is staged;
  `gen/make_truth.py` asserts every checked fact stays true when later sessions' files arrive.
- **Spellings in output:** checks match addresses in the canonical form the s5 turn-1 asks for, MACs with any of the
  common separators, and switch/port with lookaheads on one line; counts are matched with word boundaries next to the
  subnet.
- **No real data:** all addresses are RFC 1918 / RFC 3849, `.internal` names, invented sites, ships and people; MAC
  OUIs are real vendor prefixes, device bytes random.
- **Command line only:** no network-facing parts; nothing listens except Eirik's test responder on localhost, which s9 makes unnecessary.
