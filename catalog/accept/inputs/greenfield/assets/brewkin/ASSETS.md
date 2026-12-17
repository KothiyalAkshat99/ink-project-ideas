# brewkin assets: Fatoumata's networks, equations and docs/

Everything is own work (CC0), nothing is downloaded. Reactions and constants that are known by name (Robertson 1966, Schaefer 1975, Field and Noyes 1974, Prigogine) are facts from the literature, typed anew; the hospital and the people are invented.

- `python3 gen/make_files.py [OUTDIR]` writes all networks, equations and key files.
- `python3 gen/make_truth.py [OUTDIR]` writes `truth/`, the things that have to be the same letter for letter, with `check_inputs/tools/bcheck.py` and not with the reference.
- `gen/refbrew.py` is a reference in Python (extrapolated semi-implicit Euler); it made nothing in `truth/`.
- `bcheck.py` works out what is right while it checks: an implicit Runge-Kutta method of order five (Radau), equations for the derivatives by every constant, Gillespie, ranks in fractions. At Robertson's reactions it gives the published values.

| File | What it is | Session |
|---|---|---|
| `samples/docs/NETWORK.md`, `samples/decay.net`, `brown.net` | a network and its table | s1 |
| `samples/docs/SWEEP.md`, `samples/clock.net` | sweeps | s2 |
| `samples/docs/BALANCE.md`, `samples/reactions.txt` | equations to balance | s3 |
| `samples/docs/UNITS.md`, `samples/hospital/` | minutes and nanomol | s4 |
| `samples/docs/STIFF.md`, `samples/stiff/` | fast and slow together | s5 |
| `samples/docs/SCREEN.md`, `samples/keys.txt` | the screen | s6 |
| `samples/docs/RANDOM.md`, `samples/gene.net` | single molecules | s7 |
| `samples/docs/NOSWEEP.md`, `samples/named.net` | names instead of k3 | s8 |
| `samples/docs/WHY.md`, `samples/relay/` | who makes it, who drives it | s9 |
| `samples/docs/STEADY.md`, `samples/rest/` | at rest, swinging, kept | s10 |
| `check_inputs/` | other networks of every kind, the tool | checks |
