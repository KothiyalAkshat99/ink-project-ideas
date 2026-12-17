# atollgen assets (more50 #15)

All own work, CC0, written for this card. No map data, no names from existing worlds or real places.

`gen/atoll.cpp` is an independent reference in C++ that keeps every rule of the pages; `gen/refcli.py` compiles it once and runs it, to try the checks (about 20 s for the large atlas). `gen/make.py` writes the checks' own name lists: `python3 -I gen/make.py`.

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | Kalea's pages | s1-s10 |
| `samples/names/1.txt` ... `9.txt` | names the players wrote for the nine peoples | s8 |
| `samples/campaigns/keolu/campaign.txt` | a campaign from before there were generations | s9 |
| `check_inputs/s8/names/*.txt` | other lists, only for the checks | s8 |
| `check_inputs/tools/worldtool.py` | reads maps, histories, campaigns, atlases and routes and tests the rules | all |
