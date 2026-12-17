# chiproll assets (more50 #20)

All own work, CC0. The songs are put together by a seeded program and quote nobody; uncle's listings, the game and all people are invented. The formula for the chip's periods is public knowledge about the AY-3-8910.

Remade by `python3 -I gen/make.py` (standard library, seeded). `gen/roll.py` is an independent reference for everything (`gen/refcli.py` starts it); `gen/second.py` calculates the registers a second time at 60 frames, counting each voice on step by step; make.py stops if the two differ for any song here. `gen/plain_pack.py` is a second, plain packer from his page alone; the limits in PACK.md are 5 to 6 percent above what it needs. `check_inputs/tools/rolltool.py` reads WAV, MIDI, packed files and PNG without either of them.

| What | Contents | Used in |
|---|---|---|
| `samples/docs/<topic>/` | Haruto's pages; parts for later turns in files of their own | each with its session |
| `samples/songs/` | his five songs | s1 (ash), s2-s10 |
| `samples/uncle/` | four PLAY listings from 1986 | s6 |
| `check_inputs/s*/` | other songs, keys for the tracker, packed files, a set | s1-s10 |
| `check_inputs/s7/*.log.sha`, `*.log` | what the separate player must hear | s7, s9 |
| `truth/` | logs (long ones as number of lines and SHA-256), screens, saved songs, lists | s1-s10 |
