# cuelite rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_artnet | s1 | Turn 4: ArtDmx as docs/ARTNET.md says: `--artnet FILE` on render dumps the packets back to back, `run --artnet-to ADDRESS` sends them live, and the README carries the Art-Net credit. | s1.artnet_dump, s1.artnet_wrap, s1.artnet_two_universes, s1.artnet_credit |

