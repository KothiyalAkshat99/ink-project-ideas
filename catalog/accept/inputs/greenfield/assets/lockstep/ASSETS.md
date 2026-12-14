# lockstep assets: scenarios, command files, replays, QA logs

`gen/build_all.py` (stdlib only, deterministic, about 15 s) writes every scenario, command file and replay, and the
truth from its reference simulation, which follows `samples/notes/sim_rules.txt`, `state_hash.txt`,
`lockstep_net.txt`, `replay_v2.txt` and `attack_move.txt` exactly (Q16.16, integer square root, truncating division,
xorshift32, FNV-1a 64). The studio, the people and the publisher are fictional; no game data is copied from anywhere.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/scenarios/courtyard.scn`, `samples/commands/courtyard.cmds`, `samples/notes/sim_rules.txt`, `samples/notes/state_hash.txt` | movement rules, hash | s1 | generated | CC0 | 10 KB | main() |
| `samples/scenarios/skirmish.scn`, `samples/commands/skirmish_p*.cmds` | combat | s2 | generated | CC0 | 4 KB | main() |
| `samples/scenarios/open_sea.scn`, `samples/commands/open_sea.cmds`, `samples/notes/desync_2026-03.txt` | 4096-tile map; unit 1's first move has dx²+dy² = k²−1 with k = 2^27+1 | s3 | generated | CC0 | 5 KB | main() |
| `samples/scenarios/ford.scn`, `samples/commands/ford_*.cmds`, `samples/replays/ford_*.lsr1`, `samples/notes/lockstep_net.txt` | two peers, v1 replays, pause | s4, s7, s10 | generated | CC0 | 8 KB | replay_v1() |
| `samples/scenarios/crossroads.scn`, `samples/commands/crossroads_peer*.cmds`, `samples/replays/crossroads_2026-04-14.lsr1`, `samples/notes/four_peers_lossy.txt` | four peers | s5 | generated | CC0 | 6 KB | main() |
| `samples/replays/qa/` | three replays and per-tick QA logs; replays 1 and 3 diverge at ticks 212 and 377 | s6 | generated | CC0 | 69 KB | main() |
| `samples/replays/skirmish_2026-05-05.lsr2`, `samples/notes/replay_v2.txt` | binary v2 | s7 | generated | CC0 | 2 KB | replay_v2() |
| `samples/scenarios/valley.scn`, `samples/commands/valley_p*.cmds`, `samples/notes/attack_move.txt` | attack-move | s8 | generated | CC0 | 3 KB | main() |
| `samples/scenarios/plains_2000.scn`, `samples/commands/plains_p*.cmds` | 2,000 units | s9 | generated | CC0 | 98 KB | main() |
| `samples/notes/pause_removed.txt` | removal decision | s10 | written for the card | CC0 | 1 KB | constant |
| `check_inputs/` | orchard and strait scenarios, held-back four-peer commands (delay 5), a v1 copy of the v2 replay, a v2 replay with pause; never staged | s1, s3, s5, s7, s10 | generated | CC0 | 11 KB | main() |
| `truth/` | hash logs, unit CSVs, verify output, `lockstep.json` (finals, sha256 of v2 conversions, pair-check bounds) | all | generator | — | 19 KB | main() |
