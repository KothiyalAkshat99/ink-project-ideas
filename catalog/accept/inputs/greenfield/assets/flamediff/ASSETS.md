# flamediff assets: five firmware ELFs, sample dumps (v1, v2, ring snapshots), a phase log and Chen Yu's notes

`gen/build_all.py` generates everything (stdlib only, deterministic):
- `python3 -I gen/build_all.py` writes the committed set in about 80 s;
- `--big` also writes the two soak dumps in about 2.5 minutes.

`gen/fwmodel.py` holds the firmware model: about 60 hot C functions in a call graph, plus about 45 cold ones. Each
of the five builds (1.4.2 → 2.0.1) lays the model out in flash and writes it as an ELF32 ARM file (EABI5, Thumb
function symbols, `$t`/`$d` mapping symbols, GNU build-id, DWARF 4). From 1.6.0 on, six helpers are inlined. The
same model drives the sampler, so the truth comes from the sampler's own frames, never from symbolizing.

During carding an independent script decoded every dump from the notes' format descriptions and symbolized it with
GNU addr2line `-f -i` on the shipped ELFs. It reproduced every truth value: folded stacks, tops, diffs, hot lines,
per-line views, phases, ring snapshots, v2, the store and the 10 M-sample soak.

Nothing comes from outside. The company, the firmware and every name are fictional. The interrupt handler names
follow the usual Cortex-M vendor convention. The `.text` bytes are filler, because no tool here disassembles.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/elf/vac_main_{1.4.2,1.5.0,1.6.0,2.0.0,2.0.1}.elf` | symbols, line tables, inline trees; 1.5.0 adds costmap_inflate and a heap regression; 1.6.0 inlines clamp_f, lowpass_f, fast_sqrt, vec2_norm, ring_push, crc8_update; 2.0.0 adds edge_follow_step and a heavier lidar DMA interrupt | s1- | generated | CC0 | 33 KB each | fwmodel.Build, write_elf |
| `samples/dumps/stall_test_1.4.2.vprf`, `samples/notes/dump_format_v1.txt`, `samples/notes/folded_and_top.txt` | 40,000 samples; the noreturn emergency stop whose return address is the next function's first byte | s1 | generated | CC0 | 0.7 MB | make_v1 |
| `samples/dumps/nav_soak_1.4.2.vprf`, `samples/dumps/nav_soak_1.5.0.vprf`, `samples/notes/build_diff.txt` | 50,000 samples each; diff, hot lines, ISR folding | s2 | generated | CC0 | 1.7 MB | make_v1 |
| `samples/soak/factory_soak_1.5.0.vprf`, `samples/notes/factory_soak.txt` | 10,000,000 samples (v1; 1,785 distinct addresses) | s3 | generated, **not committed** | CC0 | 175 MB | big_v1 (`--big`) |
| `samples/dumps/carpet_run_1.5.0.vprf`, `samples/dumps/carpet_run_1.5.0.phases.log`, `samples/notes/phases.txt` | 60,000 samples, 5 phases logged in UTC+8 | s4 | generated | CC0 | 1.1 MB | make_v1 |
| `samples/dumps/release_1.6.0.vprf`, `samples/notes/inlining_1.6.0.txt` | 60,000 samples with inline chains | s5 | generated | CC0 | 1.0 MB | make_v1 |
| `samples/rma/unit_0412_revA.vprf`, `unit_0533_revC.vprf`, `unit_0610_revC.vprf`, `unit_0702_revB.vprf`, `samples/notes/field_returns.txt` | 64 KiB ring snapshots: wrapped, rev C alias, torn last record, unknown build id | s6 | generated | CC0 | 0.26 MB | main() |
| `samples/dumps/release_2.0.0.vprf`, `samples/notes/dump_format_v2.txt` | v2: 60,000 samples, 4 phase records, one overflow (417 lost) | s7- | generated | CC0 | 0.55 MB | make_v2 |
| `samples/notes/isr_folding_decision.txt` | the removal decision | s8 | generated | CC0 | 1 KB | NOTES |
| `samples/soak/weekend_soak_2.0.0.vprf`, `samples/notes/weekend_soak.txt` | v2, 2.0 GiB, 233,550,000 samples (1,557 copies of 6 distinct chunks) | s9 | generated, **not committed** | CC0 | 2.1 GB | big_v2 (`--big`) |
| `samples/store/…`, `samples/field/dock_{17,22,31,40}_*.vprf`, `samples/notes/symbol_store.txt` | the five ELFs under release engineers' names; 12,000-sample field dumps from four builds, v1 and v2 | s10 | generated | CC0 | 0.8 MB | main() |
| `check_inputs/garbage.vprf`, `check_inputs/depth_overflow.vprf`, `check_inputs/future_v3.vprf` | hostile headers and records; never staged | hunts | generated | CC0 | <1 KB | main() |
| `truth/flamediff.json` | build ids, folded stacks, tops, diffs, lines, phases, ring results, soak results | all | generator | — | 0.1 MB | main() |

The two soak dumps are listed in MANIFEST.json with `committed:false` and are ignored by `.gitignore`.
