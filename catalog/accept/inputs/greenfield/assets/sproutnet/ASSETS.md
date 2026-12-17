# sproutnet assets: Dilini's docs/, nets/, calls/, wand/, dawn/, old/, galle/, boards/, sweeps/, notes/

Everything is own work (CC0), nothing is downloaded. The bird names are the everyday Sinhala names of real Sri Lankan birds (koha = Asian koel,
polkichcha = magpie-robin, demalichcha = babbler, kottoruwa = barbet); the numbers are invented. The letters are real Sinhala letters, their strokes
are simple curves made up for the wand. People, the club and the Kurulla board are invented.

- `python3 -I gen/make.py` writes every CSV (seeded, about 2 s).
- `gen/refnet.cpp` is a reference trainer (`g++ -O2 -std=c++20 -pthread`). `gen/make_old.sh` makes with it the two old models in `samples/old/` and the
  three in `check_inputs/models/`. Their weights depend on the compiler's float code, so a rebuild on another machine may differ in last digits; the
  committed files are what the truth is made from.
- `python3 -I gen/make_truth.py` writes `truth/` from those model files with `check_inputs/tools/snn.py`, an independent reader that runs the nets itself.

| File | What it is | Session |
|---|---|---|
| `samples/docs/TRAIN.md`, `MODEL.md`, `EVAL.md`, `samples/nets/birds.net`, `samples/calls/` | training, the model file, eval; five callers at the balcony, 32 loudness bands a row | s1 |
| `samples/docs/WAND.md`, `samples/nets/wand*.net`, `samples/wand/train.csv`, `test.csv` | sliding layers; six letters waved in the air, 40 steps of x y z | s2 |
| `samples/docs/RECIPE.md`, `samples/sweeps/birds.sweep` | the recipe in a model; settings to try | s3 |
| `samples/docs/POWERCUT.md` | save, resume, the cut on demand | s4 |
| `samples/docs/SMALL.md`, `FITS.md`, `samples/boards/` | weights in a byte; two boards | s5 |
| `samples/docs/MEM.md`, `samples/notes/balcony-box.txt`, `samples/nets/dawn.net`, `samples/dawn/dawn.csv` | eight mornings of 16,384 numbers and a 64-layer net | s6 |
| `samples/docs/HOLDBACK.md`, `samples/notes/kandy.txt`, `samples/wand/kandy.csv`, `samples/old/wand-2026-03.snn` | the workshop; a model picked on its own test file | s7 |
| `samples/docs/THREADS.md` | threads | s8 |
| `samples/docs/CHIP.md`, `samples/old/wand-home.snn` | whole-number arithmetic and the C interface | s9 |
| `samples/docs/START.md`, `samples/notes/galle.txt`, `samples/nets/galle.net`, `samples/galle/` | a seventh letter from twelve waves each | s10 |
| `check_inputs/` | unheard calls and waves, finished models, broken nets, the home waves under another name | checks |
| `check_inputs/tools/snn.py` | runs a model file, compares models, compiles the chip code with a board that counts multiplications and guards memory | checks |
