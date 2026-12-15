# hintlog assets (ranked-simulation-instruction-playback): Johanna's module/ and lrs/

Everything is generated (own work, CC0). The hospital, module, LRS host names (`.example`) and pseudonymous nurses
are fictional. Statements follow xAPI 1.0.3 (ADL verbs attempted/interacted/asked/answered/completed, the Tin Can
`skipped` verb, account actors, `context.registration`, extensions for seq, revision and variant).

Regenerate everything (stdlib only; deterministic; ≈ 15 s, writes ≈ 150 MB):
```
python3 -I gen/make_assets.py --out .
```
`samples/lrs/year-2026/` is listed in `gen/UNCOMMITTED` and `.gitignore`; MANIFEST.json holds its hashes.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/module/module-v3.json` | 8 steps (stored shuffled, `next` chain), hints, instruction text for 3a/3b, variants A/B | s1+ | generated | CC0 | 6 KB | make_assets.py |
| `samples/lrs/statements-2026-10.json` | 300 attempts, 5593 statements, newest first; 3b rollout 15-22 Oct; DST change 25 Oct; 15 lost statements, 13 skips; 4 % statements without revision | s2+ | generated | CC0 | 3.7 MB | make_assets.py |
| `samples/module/hint-groups.yaml` | 5 prerequisite groups | s6+ | generated | CC0 | 1 KB | make_assets.py |
| `samples/lrs/year-2026/page01..40.json` (not committed) | 12000 attempts, 225834 statements | s9 | generated | CC0 | 147 MB | make_assets.py |
| `check_inputs/statements-site2-2026-11.json` | 40 attempts at another site, both revisions at once (check-only) | s3, s5 checks | generated | CC0 | 0.5 MB | make_assets.py |
| `truth/*.csv`, `truth/truth.json` | steps, attempts, revisions, side-by-side, traces, gaps, groups, cohorts, step-4 effect, evidence, year totals | s1-s10 | generator | CC0 | 0.3 MB | make_assets.py |

Staging: `samples/<dir>/` → project `<dir>/` at the session that brings it. `check_inputs/` and `truth/` are never
staged.
