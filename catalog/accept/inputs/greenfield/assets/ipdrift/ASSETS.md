# ipdrift assets — Eirik's netdata/ folder

Everything is generated (own work, CC0) or hand-written. The company, sites, ships, people and hostnames are invented
(the ferry company behind `ykf.internal`; Sundbåt). Addresses are RFC 1918 (10.x) and RFC 3849 (2001:db8::/32); MAC OUIs are
real vendor prefixes with random device bytes; `.internal` is the reserved private TLD. Nothing contacts a device: the
SNMP "switch" is a recorded walk served on 127.0.0.1 by Eirik's own stdlib responder.

Regenerate (from this folder, stdlib Python only, seed 2929; hand-written notes/tools survive a regeneration):
```
python3 -I gen/world.py --out .        # samples/netdata/** (generated parts)
python3 -I gen/make_truth.py --out .   # truth/checks.json, truth/ipam_import.csv, check_inputs/*
```
`gen/qaref.py` is the QA reference: it reads only the staged files (never the world model) and computes usage, drift
classes, locations, IPv6 attribution, history and the phpIPAM import. `make_truth.py` re-runs it for every stage
3..10 and asserts that each fact a session-N spec uses stays true when later sessions' files are staged, and that no
needle address is a string prefix of another address in the same answer.

Placement: `samples/<path>` → `<path>` in the project before turn 1 of the session listed (STAGE table in qaref.py).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size |
|---|---|---|---|---|---|
| `samples/netdata/ipam/phpipam_subnets.csv`, `phpipam_addresses.csv` | Arne's phpIPAM export: BOM, CRLF, a dotted mask, the DHCP-range custom field as full/short/two ranges/empty, MACs in four spellings, Offline and "keep" rows | s1, s3, s10 | generated | CC0 | 12 KB |
| `samples/netdata/ipam/EXPORT_NOTES.txt` | Eirik's notes on the export quirks | s1 | hand-written | CC0 | 1 KB |
| `samples/netdata/exports/hq/` (MANIFEST, kea-leases4.csv + .csv.2), `exports/alv/` (MANIFEST, kea-leases4.csv) | Kea 2.2 lease4 memfiles: renewals, released (valid_lifetime 0), expired, reclaimed, declined, a reassigned address, .csv.2-only leases, EV chargers on an unplanned VLAN | s1 | generated | CC0 | 20 KB |
| `samples/netdata/exports/{sko,nes,lauvoy}/` | ISC dhcpd.leases: repeated blocks, free/backup/abandoned, ends never, an "active" lease already ended, octal-escaped hostname; Lauvøy pulled the evening before | s2 | generated | CC0 | 40 KB |
| `samples/netdata/dns/db.ykf.internal`, `terminals.inc`, `vessels.inc`, `db.10.{20,31,32,33,41}` | BIND master files: $ORIGIN, $INCLUDE, $GENERATE, inherited owners, class/TTL forms, upper case; a PTR without trailing dot; a reverse $GENERATE ten past the forward one; orphans, missing PTRs | s2, s3 | generated | CC0 | 28 KB |
| `samples/netdata/notes/dns-copies.md`, `drift-classes.md` | how the zone copies arrive; the nine drift classes | s2, s3 | hand-written | CC0 | 3 KB |
| `samples/netdata/exports/{hq,alv}/ip-neigh.txt`, `exports/alv/alv-sw{1,2}_mac-address-table.txt`, `notes/switch-ports.md` | neighbour tables (header with the router's own addresses, FAILED/STALE entries), Cisco MAC tables with trunk, AP port and a MAC on two edge ports | s4 | generated / hand-written | CC0 | 40 KB |
| `samples/netdata/snmp/hq-core1.snmprec`, `tools/snmp_replay.py` | snmpsim-layout walk (sysName, ifName, dot1dBasePortIfIndex, dot1qTpFdbPort; 145 fdb entries) and Eirik's SNMP v2c responder (GET/GETNEXT/GETBULK, silent on a wrong community) | s4, s9 | generated / hand-written | CC0 | 23 KB |
| `samples/netdata/exports/hq-v6/`, `dns/db.ipv6.ykf.internal`, `dns/db.2001-db8-4f20.ip6.arpa`, `ipam/phpipam_*_v6.csv`, `notes/ipv6-pilot.md` | IPv6 pilot: Kea lease6 with DUID-LLT/LL/EN, ip -6 neigh with zone ids, Wi-Fi controller CSV (upper case, ::ffff: IPv4), AAAA in five spellings | s5 | generated / hand-written | CC0 | 26 KB |
| `samples/netdata/exports/breisund/`, `notes/sources.md` | MF Breisund back from refit (dhcpd + neigh); the list of nine sources | s6 | generated / hand-written | CC0 | 11 KB |
| `samples/netdata/history/<date>/<site>/`, `notes/history.md` | 28 nights 2026-03-03..30 for hq/alv, 21 for lauvoy (yard week 12–18 March missing), captured 00:30 Oslo across the DST change; consultant, new NAS, dead printers, renumbered gate, a flapping address | s7, s10 | generated / hand-written | CC0 | 1.1 MB |
| `samples/netdata/exports/sundbat-kai/`, `sundbat-verk/`, `ipam/sundbat/`, `incoming/alv-kea26/`, `notes/sundbat.md` | Windows DHCP PowerShell Export-Csv (en-US), DHCP console export list (UTF-16LE, tabs, nb-NO), Sundbåt's phpIPAM export, the first Kea 2.6 file (pool_id, &#x2c escapes, option-82 user_context) | s8 | generated / hand-written | CC0 | 28 KB |
| `samples/netdata/switches/nightly/2026-04-14/*.txt`, `switches/nightly/README.txt`, `notes/security-review-2026-04.md` | the switch team's nightly MAC tables for HQ; the security-review extract that removes SNMP | s9 | generated / hand-written | CC0 | 20 KB |
| `samples/netdata/ipam/phpipam_import_template.csv`, `notes/ipam-update-rules.md` | phpIPAM import columns; Eirik's five write-back rules | s10 | hand-written | CC0 | 2 KB |
| `truth/checks.json` | per-session facts (usage per subnet, drift classes expect/not, locations, SNMP, IPv6 attribution, explain, history, Sundbåt, s10 counts) | checks only | gen/qaref.py | — | 20 KB |
| `truth/ipam_import.csv` | expected phpIPAM import rows (14) | s10 checks | gen/qaref.py | — | 2 KB |
| `check_inputs/hq-cut/` | HQ Kea export copied mid-write (last line cut by 37 chars) | s1 hunt | make_truth.py | — | 30 KB |
| `check_inputs/dns-loop/db.loop.internal` | a zone that $INCLUDEs itself | s2 hunt | make_truth.py | — | <1 KB |

Totals: samples 1.4 MB in 271 files (all committed), truth 18 KB, check_inputs 13 KB, gen 125 KB.

Notes for checkers: usage lines are matched as "subnet, in-use count and pool size on one line"; addresses are matched
in RFC 5952 form from s5 on (the s5 turn-1 asks for it); MACs with any common separator. Each site is judged at the
`captured=` time in its own MANIFEST.txt; history nights are the Oslo dates in the folder names.
