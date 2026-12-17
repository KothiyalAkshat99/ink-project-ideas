# sproutnet — a small neural-network trainer whose models run on an 8-bit chip (C++20, CMake, standard library only, command line)

**Status:** more50 #21 · **Domain:** machine learning from scratch, tiny hardware · **Platform:** C++ command line tool; it writes C11 for a chip; no
network, no windows · **Hard milestones:** H10@s4, H18@s6, H5@s8, H12@s9

**Persona:** Dilini Wijeratne, 26, she, Colombo. By day she keeps recommendation models running for a supermarket app (employer invented and unnamed),
on machines she never sees. At night, on the balcony in Nugegoda, she builds toys that learn: a box that says which bird is shouting at half past
five, a wand for her cousin Nethmi that knows which Sinhala letter was drawn in the air. She is quick, types half the options and presses enter,
starts the next idea while the last one is still training, and has twice lost the best model she ever had because she did not know the seed. She knows
gradients by heart and memory budgets hardly at all: at work there is always a bigger machine. She writes short, cheerful, lower-case messages,
often with a result from five minutes ago, and she tells you when she was wrong.

**Why this tool:** the frameworks from work need a gigabyte to say hello. The board the makers' club solders, the bird-shaped Kurulla, has 8 KB of
flash, 1 KB of RAM and no floats. She wants to understand every number between the microphone and the blinking LED, to try things (what if the wand
listened in pieces? does depth help with a whole morning?) and to get an answer she can put in a child's hand.

**What exists:** tinygrad and micrograd (MIT) are small trainers one reads to learn, and TensorFlow Lite Micro and CMSIS-NN (Apache 2.0) run
finished models on 32-bit chips. None of them goes from a text net to counted multiplications on an 8-bit board with one set of files she can read,
resume and repeat to the byte; that path is the product.

**Place, concretely:** (1) the power goes for two hours at a time, so a night's training must survive a cut at any step; (2) labels are Sinhala letters
and bird names as people say them, in a UTF-8 file; (3) the workshops in Kandy and Galle bring other people's arms and a seventh letter.

## Stack

C++20 with GCC 13, CMake and Ninja, CTest; the standard library with `std::thread`. The chip code it writes is C11 and is compiled by gcc in tests.
Hand-written: layers and their gradients, the optimiser, the random numbers, the model format, the recompute plan, the thread reduction, the
whole-number arithmetic and the C writer. No packages, nothing fetched.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | compiler and cmake only |
| Assets | PASS | all made by a seeded script; two old models made with the reference trainer |
| Testable | PASS | the model file is text with exact floats, so a separate reader runs every net itself; training is judged by score, by equal bytes, by memory from outside |
| Reachable | PASS | `gen/refnet.cpp` passes every check; thirteen deliberate mistakes are caught (list under Concerns) |
| Size | PASS | 1.3 MB; every training in the checks is under 5 s with the reference |

## Assets

See `assets/sproutnet/ASSETS.md`. Her folder: `docs/` (one page per topic, they arrive with their session), `nets/`, `calls/` (the balcony), `wand/`,
then `dawn/`, `boards/`, `old/`, `galle/`, `sweeps/`, `notes/`.

## Product thinking

**Vision.** From a few lines of text to something that blinks at the right bird, with no step she cannot look into. A model is a file that can be read,
repeated and trusted: it carries its recipe, and it says so when its score is flattering.

**Core model.** `Net` (layers with shapes), `Model` (labels, weights, recipe), `Run` (order of rows, rate, momentum, position: everything a resume needs),
`Plan` (which layer outputs are kept and which are worked out again), `ChipModel` (bytes, sums, multiplier and shift per layer).

**Planted clashes.**
- **X1 (s3 → s4):** "the recipe is enough to make it again" is true for a whole run and false for half of one: the state in the middle is more.
- **X2 (s1 → s6):** the way back wants every layer's output, so s1 keeps them all; a dawn row alone is then 33 MB.
- **X3 (s3 → s7):** `--keep-best` on the watched file, which she asks for, is picking on the test set.
- **X4 (s1 → s8):** gradients are added row after row into one sum; threads add in another order and floats notice.
- **X5 (s5 → s9):** weights in a byte with everything between the layers still in floats; the chip has none.

**Done at month 10.** Birds and letters train from text nets, models repeat and resume to the byte on any number of threads, a whole dawn trains in 16 MB,
and `sproutnet chip` writes C that gives the same scores as the laptop with no wasted multiplication.

**Prompt guards.** C++20, CMake and Ninja, standard library only, no internet. No page, no window, no Python.

**Test surface.** `sproutnet train NET --data F --out M [--epochs --seed --lr --batch --momentum --decay --watch --keep-best --save-every --resume --mem
--stats --hold-back --threads --start-from --freeze]`; `eval M --data F [--core chip --calib F]`; `info M`; `again M`; `shrink M --out S`; `fits M --board
F`; `chip M --calib F --out DIR`; `differ A B --data F`. `SPROUT_CUT_AT=k`, `SPROUT_CUT_SAVE=k` (exit 75).

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **A net that knows the balcony birds** (add) | — | Dilini builds toys that learn, at home in Colombo, and the frameworks she uses at work will never fit on the little bird-shaped board her makers' club solders, so she is writing her own trainer, `sproutnet`, C++20 with CMake and Ninja, standard library only, no internet. First thing she wants to see is a net that learns the five callers at her balcony: `sproutnet train nets/birds.net --data calls/train.csv --epochs 30 --seed 7 --out birds.snn`, as in docs/TRAIN.md, with the model written as docs/MODEL.md says. She will judge it on calls it has not heard. | eval and the mistakes list; explaining one guess; net file errors | `docs/TRAIN.md`, `docs/MODEL.md`, `docs/EVAL.md`, `nets/birds.net`, `calls/train.csv`, `calls/test.csv` |
| 2 | **Letters in the air** (add) | — | the birds work and she has moved on: an old phone taped to a stick, waved like a wand, 40 steps of x, y, z, and six Sinhala letters to tell apart (wand/train.csv, sorted by letter again). With the layers so far it only gets there when the letter starts at the right moment. So the net needs layers that slide along the wave: `conv` and the `pool` that goes with it, as docs/WAND.md describes them, in net files, in `train`, in the model file and in `eval`. nets/wand-pool.net is the one she wants to see beat nets/wand-flat.net. | looking inside; net files with names; shapes, refusal | `docs/WAND.md`, `nets/wand-pool.net`, `nets/wand-flat.net`, `wand/train.csv`, `wand/test.csv` |
| 3 | **Every model says how it was made** (add) | — | on Tuesday she had a wand that got everything right, and she cannot make it again: no idea which seed, and maybe the data file was still the old one. From now on every model carries its recipe as docs/RECIPE.md describes it, the first part of that page, down to the seed, and when she forgets `--seed` the program picks one and writes that down too. `sproutnet info MODEL` shows the recipe. Making a model again from it, and watching a second file, come after that. | repeating a recipe; best epoch; sweep and table | `docs/RECIPE.md`, `sweeps/birds.sweep` |
| 4 | **The night the power went** (reliability) | H10 | four hours of tries were gone this morning: the power went at two, and the laptop battery died years ago. `train` should survive that. docs/POWERCUT.md says how she wants it: `--save-every N` writes what is needed next to the model, the same command with `--resume` goes on from there, and the finished file is the one she would have had without the cut, the same bytes. Since she cannot pull the plug at an exact step, the program does that itself on demand, as the page says. She will try it at many different steps. | atomic save; going on longer; overview of unfinished runs | `docs/POWERCUT.md` |
| 5 | **One byte per weight** (add) | — | Ruwan from the makers' club put the first Kurulla board on her desk: bird-shaped, 8 KB of flash, 1 KB of RAM. The wand model is already half the flash as it is. Before anything clever she wants to know how much a wand forgets when every weight is squeezed into one signed byte: `sproutnet shrink MODEL --out SMALL` as docs/SMALL.md says, and `eval` and `info` take the small file like any other. Whether it fits on a board comes after that. | memory budget; pruning with retraining; per-layer sensitivity | `docs/SMALL.md`, `docs/FITS.md`, `boards/kurulla.txt`, `boards/kurulla-mini.txt` |
| 6 | **A whole dawn in sixteen megabytes** (optimise) | H18 | she wants to know whether a deep net hears more in a whole morning than in snippets, so nets/dawn.net has 64 thin layers and a row of dawn/dawn.csv is 16,384 numbers. It should learn on the balcony box, right next to the microphone, and there it just says "Killed" (notes/balcony-box.txt, she did the sum). First step: `train --mem 16M` as docs/MEM.md says, with `--stats` to see it, learning exactly what it would have learned without. Slower is fine: each layer may be worked out up to eight times as often. | planning ahead; the trade-off, shown; inner loop | `docs/MEM.md`, `notes/balcony-box.txt`, `nets/dawn.net`, `dawn/dawn.csv` |
| 7 | **What went wrong in Kandy** (remove) | — | the workshop in Kandy was embarrassing (notes/kandy.txt): she had promised a perfect wand, and Ruwan worked out why on the train home. She had let `--keep-best` choose the epoch on the very file she then quoted her score from. So it goes: `train` refuses `--keep-best` and names `--hold-back`, which comes next. `--watch` stays, looking is fine. And the models already made that way must not flatter anyone: `info` shows on which file the epoch was picked, and `eval` adds a line `note: this model was picked on this file` when it is judged on that same file, whatever the file is called now. old/wand-2026-03.snn is one. | hold-back; comparing files, chance; seeded variation of rows | `docs/HOLDBACK.md`, `notes/kandy.txt`, `wand/kandy.csv`, `old/wand-2026-03.snn` |
| 8 | **All eight cores** (optimise) | H5 | one evening is too short for all the things she wants to try, and seven of her eight cores are asleep. `train --threads N` as in docs/THREADS.md, with the rows each thread did in `--stats`. But after all the trouble with recipes she will not give this up: the model file is the same, byte for byte, with one thread or eight, with `--mem` or without, because the recipe does not say how many there were. | resume across thread counts; parallel sweep; overhead per step | `docs/THREADS.md` |
| 9 | **The wand without the laptop** (add) | H12 | the board is charged and the wand has to leave the laptop. The chip has no floats and no divide, and a multiplication costs it as much as forty additions. `sproutnet chip MODEL --calib FILE --out DIR` writes the net as C for it: whole numbers only, the arithmetic, the functions and the memory limit exactly as docs/CHIP.md says, plus the same numbers as a text file she can check by hand. She will compile it with her own board file, count the multiplications and run whole CSVs through it. | one arithmetic, two places; tracing across host and chip; streaming inference | `docs/CHIP.md`, `old/wand-home.snn` |
| 10 | **One letter more for Galle** (support) | — | her cousin Nethmi's class in Galle builds wands on the 14th and needs a seventh letter, හ, because half of them are called Hiruni or Hasith (notes/galle.txt). There are only twelve waves of each letter, from nine-year-olds. The first sliding layer already knows what a wave looks like, and its tables are flashed on the boards they will get. So: `train nets/galle.net --start-from old/wand-home.snn --freeze 2`, as the first half of docs/START.md says, learning the rest and leaving the frozen part exactly as it was. | model card from the recipe; comparing two models; few examples, nearest prototype | `docs/START.md`, `notes/galle.txt`, `nets/galle.net`, `galle/train.csv`, `galle/test.csv`, `old/wand-home.snn` |

Shape: two sessions give her something that learns (birds, then letters), the third makes results repeatable after she loses one, a blackout brings the
first hard beat, the first board brings bytes, the balcony box runs out of memory, a bad afternoon in Kandy takes a feature out, impatience brings threads,
the chip brings whole numbers, and Nethmi's class wants one letter more.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — A net that knows the balcony birds (add)
**Turn-1 intent:** Dilini builds toys that learn, at home in Colombo, and the frameworks she uses at work will never fit on the little bird-shaped board her makers' club solders, so she is writing her own trainer, `sproutnet`, C++20 with CMake and Ninja, standard library only, no internet. First thing she wants to see is a net that learns the five callers at her balcony: `sproutnet train nets/birds.net --data calls/train.csv --epochs 30 --seed 7 --out birds.snn`, as in docs/TRAIN.md, with the model written as docs/MODEL.md says. She will judge it on calls it has not heard.
**Fixtures:** `docs/TRAIN.md`, `docs/MODEL.md`, `docs/EVAL.md`, `nets/birds.net`, `calls/train.csv`, `calls/test.csv`
**Hidden checks:** an independent reader runs the written model: at least 85 percent on unheard calls and 8 points better than nearest average (the training file is sorted by caller, so unmixed rows fail); the same seed gives the same bytes, another seed another net; one line per epoch; (turn 3) eval tells the truth about a known and an own model; (turn 5) a misspelt layer and a wrong last layer are refused with line or numbers.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | layers, gradients, model file |
| 2 | B? | it calls everything trishaw, the last one in the file | rows not mixed |
| 3 | add | a loss does not tell her anything: `eval` on the test calls as in docs/EVAL.md, how many are right and who is taken for whom | eval and the mistakes list |
| 4 | add | she stands at the railing and wants to argue with it: for one row of a file, the three likeliest callers with how sure it is, the bands that spoke most for the winner, and the most similar call in the training file (no spec) | explaining one guess |
| 5 | add | she typed `dens 24` and later ended a net in 4 for five callers: a net file that makes no sense is refused before training, with the line or both numbers | net file errors |
| 6 | Q | why the numbers are divided by 256 first, and what would happen without (explain only) | input scaling |
| 7 | T | a test that nudges every weight of a tiny net and compares the change with the slope it works out | gradient test |
| 8 | wrap | README: how to train the birds | — |

### S2 — Letters in the air (add)
**Turn-1 intent:** the birds work and she has moved on: an old phone taped to a stick, waved like a wand, 40 steps of x, y, z, and six Sinhala letters to tell apart (wand/train.csv, sorted by letter again). With the layers so far it only gets there when the letter starts at the right moment. So the net needs layers that slide along the wave: `conv` and the `pool` that goes with it, as docs/WAND.md describes them, in net files, in `train`, in the model file and in `eval`. nets/wand-pool.net is the one she wants to see beat nets/wand-flat.net.
**Fixtures:** `docs/WAND.md`, `nets/wand-pool.net`, `nets/wand-flat.net`, `wand/train.csv`, `wand/test.csv`
**Hidden checks:** the wand net gets at least 92 percent of unseen waves with two seeds (an independent reader runs the model file); eval on a known wand model equals the truth mistake by mistake; eval and an own model agree; same seed, same bytes; (turn 6) a pattern wider than its input is refused with its line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sliding layers and their gradients |
| 2 | B? | ර comes out as ය far too often: they are mirror images | order of steps inside a pattern |
| 3 | add | what did it learn? for every pattern of the first layer, the moment in wand/train.csv where it answers loudest: letter, row, steps, and the three curves there drawn as text, so she can recognise the hook of ක (no spec) | looking inside |
| 4 | M | she keeps retyping the same net with one number changed: a net file may say `conv 12 9 relu x2` for two layers in a row, and numbers may come from the command line as `--set width=12` where the file says `width` (no spec) | net files with names |
| 5 | Q | what pool throws away, and when that hurts (explain only) | invariance |
| 6 | add | a pattern of 9 steps over 8 steps just crashed: refuse it with the line of the net file, and say how many steps come in at each layer when she asks for the shape of a net | shapes, refusal |
| 7 | wrap | README: the wand | — |

### S3 — Every model says how it was made (add)
**Turn-1 intent:** on Tuesday she had a wand that got everything right, and she cannot make it again: no idea which seed, and maybe the data file was still the old one. From now on every model carries its recipe as docs/RECIPE.md describes it, the first part of that page, down to the seed, and when she forgets `--seed` the program picks one and writes that down too. `sproutnet info MODEL` shows the recipe. Making a model again from it, and watching a second file, come after that.
**Fixtures:** `docs/RECIPE.md`, `sweeps/birds.sweep`
**Hidden checks:** info on a known model equals the truth; the recipe names the data file's rows and CRC and every option, given or not; a model trained without a seed is made again, byte for byte, from the seed that info shows, and two such trainings differ; (turn 3) `again` says same; (turn 5) the watched file and the kept epoch are in the recipe and the kept weights are those of the best epoch (after s7: a refusal naming --hold-back).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | provenance in the file |
| 2 | B? | typed the seed from info and got another net | the seed that was really used |
| 3 | add | `sproutnet again MODEL`: make it once more from its own recipe and say whether it came out the same; if the data file has changed since, say that first | repeating a recipe |
| 4 | C? | it says the data file changed, she only renamed it | crc, not name |
| 5 | add | training too long makes it worse: `--watch FILE` says after each epoch how many of that file are right, and `--keep-best` keeps the best epoch, both in the recipe | best epoch |
| 6 | add | a folder of tries instead of her terminal history: run every combination in sweeps/birds.sweep, one model each, and a table with the settings, the score on the watched file and the spread over seeds, best first; a broken-off sweep goes on where it was (no spec) | sweep and table |
| 7 | Q | if two seeds differ by three points, which number should she tell people (explain only) | spread |
| 8 | wrap | README: recipes | — |

### S4 — The night the power went (reliability)
**Hard part:** going on after a cut must give the file she would have had anyway. The weights are the obvious part; the push left over from earlier
steps, the lowered rate, the order of the rows in this epoch, the place in it and the random numbers still to come are the ones that get forgotten.
Dilini sees it fail as: the resumed wand is good but not the same file; only cuts right after an epoch work; after a cut during a save there is nothing
left to go on from. The check cuts a run at 13 steps (before the first save, on a save, one after it, on the last step of an epoch, in the last epoch),
resumes each and compares the finished files byte for byte with an uncut run.
**Turn-1 intent:** four hours of tries were gone this morning: the power went at two, and the laptop battery died years ago. `train` should survive that. docs/POWERCUT.md says how she wants it: `--save-every N` writes what is needed next to the model, the same command with `--resume` goes on from there, and the finished file is the one she would have had without the cut, the same bytes. Since she cannot pull the plug at an exact step, the program does that itself on demand, as the page says. She will try it at many different steps.
**Fixtures:** `docs/POWERCUT.md`
**Hidden checks:** HARD H10: cuts at 13 steps of a wand training with momentum and a falling rate, and at seven steps around epoch ends of a bird training, each resumed, all equal to the uncut file; every cut really ends with exit code 75; (turn 3) cuts halfway through writing a save; (turn 4) with --keep-best; (turn 5) three epochs and four more equal seven.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | complete state |
| 2 | B? | a cut at step 18 gives another file, at step 17 not | position inside an epoch |
| 3 | add | knowing her luck it goes while it is saving: `SPROUT_CUT_SAVE=k` dies halfway through the k-th save, and `--resume` still has the one before | atomic save |
| 4 | B? | the best epoch was before the cut, and the resumed run kept a worse one | best-so-far is state |
| 5 | add | the wand was still getting better when it stopped: `--resume` on a finished training with a larger `--epochs` goes on, and ends as if it had been that long from the start | going on longer |
| 6 | add | three trainings were running last night and she has no idea which got how far: a command that looks through a folder for unfinished ones and says for each the epoch, step, last loss, when it was saved and the command that goes on (no spec) | overview of unfinished runs |
| 7 | Q | how often should she save (explain only) | cost against loss |
| 8 | wrap | README: power cuts | — |

### S5 — One byte per weight (add)
**Turn-1 intent:** Ruwan from the makers' club put the first Kurulla board on her desk: bird-shaped, 8 KB of flash, 1 KB of RAM. The wand model is already half the flash as it is. Before anything clever she wants to know how much a wand forgets when every weight is squeezed into one signed byte: `sproutnet shrink MODEL --out SMALL` as docs/SMALL.md says, and `eval` and `info` take the small file like any other. Whether it fits on a board comes after that.
**Fixtures:** `docs/SMALL.md`, `docs/FITS.md`, `boards/kurulla.txt`, `boards/kurulla-mini.txt`
**Hidden checks:** every weight of two known models is the rounded one with the layer's own scale, b numbers, labels and recipe untouched; eval on the small file equals an independent run with the rounded weights; (turn 3) flash and RAM of three models on two boards, fitting or not, with the exit code.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rounding per layer |
| 2 | B? | one weight in the first layer is -42 and her pocket calculator says -42.6 | rounding |
| 3 | add | does it fit: `sproutnet fits MODEL --board boards/kurulla.txt` as in docs/FITS.md, flash, ram and a yes or no, also for the keyring board | memory budget |
| 4 | Q | why the biggest weight decides for the whole layer (explain only) | scale |
| 5 | add | half the weights are almost zero anyway: set the smallest ones to zero a few percent at a time, train a little after each step, stop when the watched score falls by more than she allows, and show flash if zeros cost nothing (no spec) | pruning with retraining |
| 6 | L | which layer suffers: squeeze one layer at a time, also to 4 bits, and show the score for each, so she knows where to be careful (no spec) | per-layer sensitivity |
| 7 | wrap | README: small models | — |

### S6 — A whole dawn in sixteen megabytes (optimise)
**Hard part:** the way back through the net needs what every layer put out on the way forward, and for one row of a whole morning that is 33 MB. The way out is
to keep a few and work the others out again, in the right order, and to let nothing else grow. Dilini sees it fail as: "Killed" on the box although the
program says 12 MB; a net that learns something different with `--mem`; or a training that works every layer out sixty times because it starts from the
row each time. The check trains the same two ways, compares the weights, measures the peak memory from outside (at most 35 MB; the plain way needs 39 even
in the leanest form), and reads the counters.
**Turn-1 intent:** she wants to know whether a deep net hears more in a whole morning than in snippets, so nets/dawn.net has 64 thin layers and a row of dawn/dawn.csv is 16,384 numbers. It should learn on the balcony box, right next to the microphone, and there it just says "Killed" (notes/balcony-box.txt, she did the sum). First step: `train --mem 16M` as docs/MEM.md says, with `--stats` to see it, learning exactly what it would have learned without. Slower is fine: each layer may be worked out up to eight times as often.
**Fixtures:** `docs/MEM.md`, `notes/balcony-box.txt`, `nets/dawn.net`, `dawn/dawn.csv`
**Hidden checks:** HARD H18: with --mem 16M the dawn net ends with the same weights as without; peak memory of the process at most 35 MB; peak_layer_bytes at most 16 MiB; layer_runs between 528 and 4,224 (reference 1,576); a small net with a small limit also unchanged; (turn 3) 100 KB is refused with the least that works, and that number works.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | recompute instead of keep |
| 2 | C? | --stats says 12 MB and /usr/bin/time says 60 | memory not counted |
| 3 | add | she guesses a number every time: a limit that cannot work is refused before anything is trained, and it names the least that does | planning ahead |
| 4 | B? | with --mem 16M the third layer learns nothing | slopes of recomputed parts |
| 5 | add | how much time does memory buy: a `plan` for a net and a batch without training, peak memory and layer runs for a handful of limits from everything kept to the very least, as a small table, and which layers it would keep (no spec) | the trade-off, shown |
| 6 | L | the box is slow: find where the time goes in a conv over a long row and make it at least clearly faster, same weights, same memory (no spec) | inner loop |
| 7 | Q | does she need --mem with `--batch 1` as well (explain only) | per-row memory |
| 8 | wrap | README: the balcony box | — |

### S7 — What went wrong in Kandy (remove)
**Turn-1 intent:** the workshop in Kandy was embarrassing (notes/kandy.txt): she had promised a perfect wand, and Ruwan worked out why on the train home. She had let `--keep-best` choose the epoch on the very file she then quoted her score from. So it goes: `train` refuses `--keep-best` and names `--hold-back`, which comes next. `--watch` stays, looking is fine. And the models already made that way must not flatter anyone: `info` shows on which file the epoch was picked, and `eval` adds a line `note: this model was picked on this file` when it is judged on that same file, whatever the file is called now. old/wand-2026-03.snn is one.
**Fixtures:** `docs/HOLDBACK.md`, `notes/kandy.txt`, `wand/kandy.csv`, `old/wand-2026-03.snn`
**Hidden checks:** --keep-best is refused and points to --hold-back; info on the March model says `kept: 13 (picked on wand/test.csv)`; eval on a renamed copy of that file carries the note, on the Kandy waves it does not; --watch still prints its counts; (turn 3) --hold-back puts the same share of every label aside, writes it into the recipe, learns well and repeats with the seed.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, honest old models |
| 2 | B? | renamed the test file and the note was gone | crc, not name |
| 3 | add | the honest way: `--hold-back 20` as in docs/HOLDBACK.md, rows put aside from the training file itself, never learned from, and the epoch picked on those | hold-back |
| 4 | C? | `again` on the March wand says "different" | what cannot be repeated any more |
| 5 | add | she wants to see Kandy coming next time: judge one model on several files side by side, per letter, with the gap between home and elsewhere, and mark gaps too large to be luck for that many waves (no spec) | comparing files, chance |
| 6 | add | and make home more like Kandy: while training, tilt, stretch and shake the waves a little, how much is given in the net's recipe, always the same for the same seed (no spec) | seeded variation of rows |
| 7 | wrap | changelog: what went and why | — |

### S8 — All eight cores (optimise)
**Hard part:** floats do not add up the same in another order. As soon as rows are shared between threads, whoever finishes first adds first, or each
thread adds its own rows and the sums are put together: either way the file depends on the number of threads. Dilini sees it fail as: eight threads give a
wand that is just as good and not the same file; the same eight threads give two files on two evenings; a batch of 3 hangs. The check compares the files for
one, three, five and eight threads on three nets, with `--mem` and after a resume with another number, byte for byte, and looks that every thread did rows.
**Turn-1 intent:** one evening is too short for all the things she wants to try, and seven of her eight cores are asleep. `train --threads N` as in docs/THREADS.md, with the rows each thread did in `--stats`. But after all the trouble with recipes she will not give this up: the model file is the same, byte for byte, with one thread or eight, with `--mem` or without, because the recipe does not say how many there were.
**Fixtures:** `docs/THREADS.md`
**Hidden checks:** HARD H5: equal files for 1 and 8, 8 and 3, 1 and 5 threads (a batch of 37), a batch of 3 on 8 threads, and the dawn net with 2 threads and --mem; four threads on the dawn net all did rows; (turn 3) cut on one thread, finished on four, the same file.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fixed order of adding |
| 2 | B? | `--threads 8` gives another file than `--threads 4`, both fine | reduction per thread |
| 3 | add | it was cut while it ran on one core, and she goes on with four: the same file, also with the saves made meanwhile | resume across thread counts |
| 4 | optimise | the sweep runs one try after the other: share the cores between tries, the table and the models stay the same, and Ctrl-C leaves finished tries alone (no spec) | parallel sweep |
| 5 | L | eight threads are barely twice as fast on the birds: show how long threads wait, and make small nets profit too, without touching the file (no spec) | overhead per step |
| 6 | Q | why not simply let every thread add into the same sum with a lock (explain only) | order |
| 7 | wrap | README: threads | — |

### S9 — The wand without the laptop (add)
**Hard part:** the chip has bytes, 32-bit sums and an expensive multiplication, so the floats of s5 between the layers have to go, and the C must do
exactly the arithmetic of the page, in little memory, without a wasted step. Dilini sees it fail as: the board says ය and the laptop ර for the same wave;
the sum is rounded before it is clamped; it runs over the 480 bytes and the LED freezes; a guess takes a second because it multiplies by all the zeros.
The check compiles the written C with a board file of its own that counts every multiplication and puts guard bytes around the memory, runs
every row of three files, and compares scores with a separate whole-number run of `sprout_net.txt`.
**Turn-1 intent:** the board is charged and the wand has to leave the laptop. The chip has no floats and no divide, and a multiplication costs it as much as forty additions. `sproutnet chip MODEL --calib FILE --out DIR` writes the net as C for it: whole numbers only, the arithmetic, the functions and the memory limit exactly as docs/CHIP.md says, plus the same numbers as a text file she can check by hand. She will compile it with her own board file, count the multiplications and run whole CSVs through it.
**Fixtures:** `docs/CHIP.md`, `old/wand-home.snn`
**Hidden checks:** HARD H12: for three models the compiled C gives on every row the scores of an independent run of sprout_net.txt, whose weights are the model's rounded ones; multiplications at most one per non-zero incoming byte and weight, scalings one per number between layers; SPROUT_RAM_BYTES at most two neighbouring layers and nothing written outside; no float, 64-bit number or malloc; within four points of the float model; (turn 3) eval with the chip core gives the chip's score.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | whole-number net, C writer |
| 2 | B? | on the board the scores are off by a little from her hand sum | rounding in the shift |
| 3 | add | she does not want to flash a board to know the score: `eval --core chip --calib FILE` judges on the laptop with exactly the chip's numbers | one arithmetic, two places |
| 4 | Q | why 16384 to 32767 for the multiplier (explain only) | precision of m and s |
| 5 | add | when the board is wrong she wants to know where: for one row a trace, layer by layer, of the bytes between layers, from the laptop and, through a hook in the C, from the board, and a command that puts two traces side by side and stops at the first difference (no spec) | tracing across host and chip |
| 6 | add | the wand waves all the time: feed it step by step, keep only the last 40 in a ring, and guess after every step without working out again what the sliding layers already did for the old steps (no spec) | streaming inference |
| 7 | wrap | README: onto the board | — |

### S10 — One letter more for Galle (support)
**Turn-1 intent:** her cousin Nethmi's class in Galle builds wands on the 14th and needs a seventh letter, හ, because half of them are called Hiruni or Hasith (notes/galle.txt). There are only twelve waves of each letter, from nine-year-olds. The first sliding layer already knows what a wave looks like, and its tables are flashed on the boards they will get. So: `train nets/galle.net --start-from old/wand-home.snn --freeze 2`, as the first half of docs/START.md says, learning the rest and leaving the frozen part exactly as it was.
**Fixtures:** `docs/START.md`, `notes/galle.txt`, `nets/galle.net`, `galle/train.csv`, `galle/test.csv`, `old/wand-home.snn`
**Hidden checks:** the first two layers of the new model are the old ones line for line and the rest changed; at least 88 percent of the class's seven letters; the recipe names the model it started from by CRC and the frozen layers; a layer of another shape cannot be frozen and is named; (turn 4) `differ` on two old wands and the Kandy waves equals the truth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | starting weights, frozen layers |
| 2 | B? | after training the first layer is a tiny bit different | momentum on frozen layers |
| 3 | add | a slip of paper for every wand, as text to print on half a page, in Sinhala letters with English words: the letters it knows, how it was made, what it mixes up most, flash and ram, and its score in honest words (no spec) | model card from the recipe |
| 4 | add | is the new wand better for everyone or only for Galle: `differ` as in docs/START.md, the waves on which two models disagree | comparing two models |
| 5 | add | the class will invent letters on the spot: teach a letter from five waves without training, by remembering what the layer before the last says about them, and say how that compares with really training (no spec) | few examples, nearest prototype |
| 6 | T | a test that the flashed tables of the frozen layer come out of `chip` byte for byte the same | frozen through to C |
| 7 | wrap | README and a page for the class | — |

## Concerns

- The checks never compare weights with the reference's: initial weights, random numbers and loop order are the model's choice. Scores have wide margins
  (reference 93-96 against 85 asked for the birds, 98-100 against 92 for the wand, 99 against 88 for Galle, over several seeds).
- `gen/refnet.cpp` passes every spec. Mistakes tried and caught: rows not mixed, momentum, rate, random state, best epoch or place in the epoch lost on
  resume, a forgotten seed not written, weights cut off instead of rounded, `--mem` ignored, sums per thread, zeros multiplied, the rounding in the shift
  left out on the chip. A save written over the old one is caught by the cut halfway through a save.
- Equal bytes are asked for on one machine with one build, which plain C++ gives when the order of additions is fixed.
- If the product works a batch layer by layer instead of row by row, `--batch 2` doubles what it keeps; the limit of 16 MB is still reachable (reference
  down to 5 MB for one row).
