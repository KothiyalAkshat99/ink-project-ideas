# treebuild — phylogenetics toolkit for a classroom and a thesis (Rust, Cargo, vendored clap/serde/csv/rand_chacha/rayon/indicatif; shared-folder class batch mode with SVG + CSV/Markdown results in s10, offline)

**Status:** new (ported 2026-12-11; s10 is a shared-folder class batch mode) · **Domain:** science / bioinformatics · **Depth:** 5/5

**Persona:** Tomás, 38, bioinformatics analyst in a university sequencing lab in southern Chile and part-time
master's student working on COI barcodes of native frogs. He writes R and Python pipelines and runs command-line
aligners on the lab cluster every week; Rust is new to him. Once a week he also runs a phylogenetics practical for a
class of 30 secondary-school students on offline Linux lab PCs, and his supervisor wants bootstrap and likelihood
methods for the thesis. He checks each tree against the published phylogeny before trusting it, with his own small
Newick checking script (`tools/nwkcheck.py`).

**Why not an existing tool:**
- The department's GUI package is Windows-first and hides the intermediate numbers.
- The classic command-line phylogeny suite is old and its inputs are fiddly.
- The big maximum-likelihood programs are excellent, but overkill and hard for teenagers.
- His R and Python scripts need package mirrors and don't run on the offline lab PCs.

He wants one small binary that does the classroom path (distances, NJ, UPGMA, pictures) and the thesis path
(alignment, bootstrap, ML, consensus), with numbers he can check by hand on a 4-taxon example.

## Stack

**Language / toolchain:** Rust 1.100 (edition 2021), Cargo, `cargo test --offline` (unit tests next to each module,
integration tests under `tests/` running the binary).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| clap 4.5 (derive) | the `dist`/`nj`/`align`/`boot`/`ml`… subcommands with typed options and generated help | `vendor/` via `cargo vendor` | s1 |
| serde + serde_json 1 | the `Run` record (inputs, options, seed, outputs) and JSON summaries for the supervisor | `vendor/` | s1 |
| csv 1.3 | distance matrices in and out (quoted taxon names, CRLF from Windows GUI exports) | `vendor/` | s1 |
| rand 0.9 + rand_chacha 0.9 | seeded bootstrap resampling with a portable, documented stream (ChaCha8, never `StdRng`) | `vendor/` | s4 (pre-vendored in s1) |
| rayon 1.10 | bootstrap replicates and the 1100-taxon distance matrix in parallel, deterministic reduction | `vendor/` | s4 (pre-vendored in s1) |
| indicatif 0.17 | ML search progress on stderr, so a long run visibly is not stuck | `vendor/` | s9 |

**Kept hand-written (the measurable core):** FASTA/PHYLIP/Newick parsers, Gotoh alignment and progressive MSA,
distance models, NJ/UPGMA, rerooting, bootstrap support counting, Felsenstein pruning + NNI + branch optimisation,
consensus and RF, the SVG drawer. No bio or phylogenetics crate (rust-bio, bio, phylotree, newick) and no linear
algebra crate (nalgebra) is vendored; in s1 Tomás rules them out because the students must be able to follow a
number from the matrix to the branch.

**System libraries (pkg-config):** none.

**Vendoring:** FRAMEWORKS.md → Rust recipe: `cargo generate-lockfile && cargo vendor vendor > .cargo/config.toml`
(no `-q`; check the `replace-with = "vendored-sources"` stanza). `vendor/`, `target/` and `.cargo-home/` are gitignored;
`Cargo.lock` and `.cargo/config.toml` are tracked. Build with `CARGO_HOME=$PWD/.cargo-home cargo build --offline`.

**Growth set:** s1 vendors clap, serde/serde_json, csv, rand + rand_chacha and rayon (the bootstrap is certain to
come). s9: the tester adds indicatif to Cargo.toml, re-vendors and updates Cargo.lock before the session; the turn that asks
for progress tells the model it was added. s10 adds no crates: the class mode reads and writes files in a folder the
lab PCs already share (no network code).

**Size:** `vendor/` ≈ 20 MB for the s1 set, ≈ 22 MB after s9 (indicatif), gitignored; `target/` ≈ 150–250 MB with `[profile.dev] debug = 0` (set in s1; default debug info
doubles it), gitignored. Tracked repo < 3 MB: alignments are small text (the 1100 × 658 set is ≈ 0.8 MB); his
`genbank/` downloads (≈ 0.3 MB) and `data/` sets sit in the project (`data/s9/all1100.fasta` 0.76 MB is in the
asset set); the 5000-taxon stress set is generated before s9 and gitignored.

## Feasibility

**Verdict: FIX**, checked 2026-12-07; re-checked 2026-12-11 for the s10 class batch mode.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | clap, serde, csv, rand/rand_chacha, rayon, indicatif: plain `cargo vendor` |
| Run offline | PASS | local FASTA/Newick; the class mode works on a folder the lab PCs already share, no network code |
| Assets obtainable | PASS | real GenBank COI/cyt b records of Eupsophus, Batrachyla and a Telmatobufo outgroup (NCBI, no use restrictions) for raw material; every exactly-checked set is simulated on a known tree |
| Testable objectively | PASS | reference distances, NJ/UPGMA, Γ4 rates and Felsenstein lnL computed by the generator; true trees and clades known |
| Size | PASS | all sequence data < 1 MB each; the 1100-taxon set 0.76 MB generated in ≈ 55 s and committed |
| Growth | PASS | 10 sessions from distances to ML, consensus, speed and a class batch mode |
| Vendored weight | PASS | vendor ≈ 20 → 22 MB; target ≈ 150–250 MB with `debug = 0` |

**Fixes applied:**
- `[profile.dev] debug = 0` from s1.
- s10 no longer bundles "clean up the code" with the class work: a teacher whose students got lost needs the class
  command, Spanish messages and the class folder, not a refactor (session kind: remove/outside).
- 2026-12-11: s10's class delivery is `treebuild clase lote`: students drop FASTA files into a
  folder the lab PCs already share; the teacher's run writes one result folder per file (SVG tree, distance matrix as
  CSV and as a Markdown table, Spanish `error.txt` when it fails) plus a `resumen.md`. Same place in the arc (class
  handover, many students at once, Spanish errors, size limit, location precedence).
- Fixtures point at Tomás's `data/` and `genbank/` folders; s3 reads and s6 protein come from real GenBank records.

## Assets

**Where the persona keeps it:** `genbank/` (his downloads) and `data/sN/` (the sets for each step) inside the project;
class exercises in `data/s10/`.
**Local set:** `assets/treebuild/`, 1.7 MB of samples (43 files incl. the s9 set and `tools/nwkcheck.py`); truth 46 files.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| genbank/: 175 Eupsophus COI, 137 Batrachyla COI, 60 Eupsophus cyt b (4 flagged UNVERIFIED_CONTAM), Telmatobufo COI cut from a mitogenome | NCBI GenBank via E-utilities (NCBI places no restrictions on use; accessions kept) | 280 KB | s3 raw material, s5 outgroup, s6 protein source, class demos |
| data/s1, s2, s4, s7, s8: simulated alignments and tree sets (HKY+Γ on random trees, specimen codes like `TM031_Puyehue`) | generated (gen_treebuild.py, seed 5) | 360 KB | s1 distances/NJ, s2 UPGMA/Γ/gaps, s4 bootstrap clades, s7 lnL, s8 consensus/RF |
| data/s3/raw40.fasta | derived from the real COI records (trimmed ends, N tails, one reverse-complemented) | 27 KB | s3 alignment + revcomp judgement |
| data/s6/ | simulated IUPAC set + real cyt b translated with the vertebrate mito code | 30 KB | s6 X1 |
| data/s10/ | generated class exercises (CRLF, unaligned, capitalised name) | 8 KB | s10 class batch mode |
| data/s9/all1100.fasta | generated (`--bulk --taxa 1100 --dup-groups 40 --dups 140`), committed | 0.76 MB | s9 speed, duplicate haplotypes |
| tools/nwkcheck.py | his Newick checking script (own work, stdlib): leaves, splits with support, branch length per split, root-to-tip | 6 KB | every tree check reads trees with it |

**Generated at session time (not stored):** 5000-taxon stress set with `--taxa 5000` (≈ 3.5 MB).
**Truth:** exact distance matrices (p/JC/K2P/Γ-K2P, complete deletion), reference NJ/UPGMA Newick with stated
negative-branch and tie rules, true trees/clades, lnL under JC/K2P/HKY+Γ4, Γ4 category rates, revcomp read id.
**Gaps / synthesised stand-ins:** none blocking; majority-rule/RF truth is in `truth/s8e.json`, computed from the stored trees.

## Product thinking

**Vision.** A teachable, inspectable phylogenetics pipeline: sequences → alignment → distances/likelihood → trees →
support → pictures. Every intermediate is printable as CSV or Newick, so a student can follow a number from the matrix
to the branch.

**Who uses it and why.**
- Tomás for the thesis (about 180 COI sequences, 650 bp).
- His class of 30 students (small exercise sets).
- His supervisor, who reads the outputs and asks methodological questions.

**Core domain model.**
- `Sequence`: name, residues, alphabet.
- `Alignment`: columns, with gap and ambiguity handling.
- `DistanceMatrix`: model, gamma, deletion policy.
- `Tree`: nodes, branch lengths, rooted flag, support values. Stored unrooted-capable, with multifurcation allowed
  later.
- `Model`: JC69/K2P/HKY with parameters.
- `Run`: inputs, options, seed and outputs, kept for reproducibility (serialised with serde as `run.json` next to
  every output).

**What makes it grow over months.** The thesis needs MSA, bootstrap and ML. The class needs pictures and simple
commands. The supervisor wants consensus trees and RF distances between methods. A collaborator sends protein data
and sequences with IUPAC codes. The full Chilean frog dataset (1000+ sequences from GenBank-exported files on a USB
stick) brings speed.

**Hard technical cores.**
- FASTA/PHYLIP parsing: interleaved PHYLIP, 10-char names, relaxed PHYLIP.
- Needleman–Wunsch with affine gaps (Gotoh), traceback ties.
- Progressive MSA via guide tree and profile alignment.
- Distance models: p, JC69, K2P, gamma-corrected with α; saturation (p ≥ 0.75 → undefined distance).
- NJ (Saitou–Nei with negative branch handling); UPGMA.
- Newick I/O: quoted labels, comments `[...]`, support as internal labels vs `[&support]`.
- Rerooting (outgroup, midpoint); bootstrap with a defined resampling protocol; majority-rule consensus with
  multifurcations; Robinson–Foulds.
- Felsenstein pruning likelihood under JC/K2P/HKY + Γ (discrete 4 categories); NNI hill-climbing; branch length
  optimisation (Brent/Newton).
- IUPAC ambiguity in likelihood (partial-likelihood vectors) and in distances.
- Protein alphabet (Poisson/JTT matrix from file).
- SVG tree drawing (rectangular, labels, scale bar).
- Speed at 1000 taxa.

**Done at month 10.** `treebuild` aligns DNA/protein, computes distances under several models with clear
gap/ambiguity policies, builds NJ/UPGMA/ML trees, runs bootstrap, reroots, builds consensus trees, compares trees
(RF), draws SVG trees, and handles 1000 taxa in minutes, in parallel with reproducible seeds. A classroom mode has short
commands, friendly Spanish errors and a batch mode over the class's shared folder that leaves each student an SVG
tree and the distance matrix as a table, and there is a README in English and Spanish.

**Prompt guards.**
- Every session's sequences are under `data/sN/` before the session. Turn 1 says where the data is.
- Bug prompts give the exact taxa pair, the number he expected and the number shown (e.g. E. calcaratus vs E. roseus
  expected about 0.087 K2P, shown 0.121).
- Q turns ask for an explanation only, no changes yet.
- Turn 1 of s1 names the vendored crates (clap, serde, csv, rand and rayon are vendored; school PCs offline, nothing
  else). The environment sets the offline variables from FRAMEWORKS.md
  (`CARGO_HOME`, `CARGO_NET_OFFLINE`). No prompt ever asks to install or download anything.

**Product over months:** distances + NJ → UPGMA + models + gap options → align raw sequences → bootstrap → rooting +
pictures → ambiguity codes + protein (clash) → ML → consensus + RF (clash) → 1000 taxa (optimise, progress) →
classroom simplification + class folder batch mode + Spanish messages + handover README.

**Planted clashes (X):**
- **X1 (s1 → s6): ACGT strings vs ambiguity and protein.** s1–s5 only use clean ACGT alignments with `-` gaps, so the
  natural representation is a byte string or a 2-bit code per site, with distances counting mismatches. In s6 the
  collaborator's sequences have IUPAC codes (R, Y, N, and N-runs from bad reads), and there is a protein dataset. The
  2-bit encoding can't hold R/Y/N, and mismatch counting has no rule for R vs A. The deletion policy (pairwise vs
  complete) changes every distance. The alphabet must become a parameter all the way into likelihood.
- **X2 (s1 → s8): rooted binary nodes vs multifurcating consensus.** NJ output is naturally stored as a rooted binary
  structure (root = last join), and s5 rerooting probably mutates that. In s8 majority-rule consensus produces
  polytomies, and RF distances need unrooted bipartitions. A binary left/right node struct, or "root = where NJ
  ended", breaks; support values must move correctly on reroot (they are edge properties, not node properties).
- **X3 (s4 → s7): bootstrap = rerun NJ on resampled matrices.** The bootstrap pipeline is built around distance
  matrices. In s7 the supervisor wants ML bootstrap, which needs resampled alignments through the likelihood engine
  plus deterministic seeding, so the resampling must move from the matrix level to the alignment-column level. With
  rayon, "deterministic" also means one RNG stream per replicate derived from the seed, not one shared stream whose
  order depends on thread scheduling.

**Fixtures:**
- Tomás's `data/` sets (see Assets) are simulated on known trees (JC/K2P/HKY + Γ, seeded) with our own Python
  simulator; s3 raw reads and the s6 protein set are derived from real GenBank COI / cyt b records in `genbank/`.
- Planted: saturated pairs, identical sequences, IUPAC/N-runs, gaps.
- Truth: distances from a reference implementation; NJ trees on given matrices (exact topology, branch lengths
  ±1e-6); likelihood of fixed trees ±1e-4 log-units.
- ML-search checks: log-likelihood ≥ truth − 0.5 and RF to the true tree ≤ the stated bound.
- Bootstrap: since RNG streams differ, judged by support for strongly true clades (≥ 95) and weak clades (< 70)
  within ranges, plus exact results under `--replicates FILE` (given column-index lists).

**Test surface:**
- `treebuild dist ALN --model k2p [--gamma A] [--deletion pairwise|complete]` → CSV matrix.
- `treebuild nj|upgma ALN|MATRIX` → Newick.
- `treebuild align SEQS` → FASTA.
- `treebuild boot`, `treebuild reroot`, `treebuild ml`, `treebuild consensus`, `treebuild rf`, `treebuild draw` →
  SVG.
- `treebuild --script FILE`.
- Checks read Newick with Tomás's `tools/nwkcheck.py` (topology via bipartitions, lengths by edge, support per split).
- `cargo test --offline` must pass. From s10, `treebuild clase lote CARPETA` is checked by its output folder:
  per-file `arbol.svg` (leaf `<text>` count), `matriz.csv` / `matriz.md` (values equal `dist`), Spanish `error.txt`,
  `resumen.md` listing every file with ok/error.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Distances + NJ** (add) | aligned COI FASTA → p/JC/K2P matrix as CSV and an NJ tree in Newick; then PHYLIP input, an alignment summary (`info`: variable/informative sites, base composition), PHYLIP matrix export | K2P exact; p ≥ 0.75 JC/K2P undefined → error/NA not NaN in Newick; identical sequences distance 0 → zero branch; NJ negative branch → set 0 + adjust sibling (stated); interleaved/relaxed PHYLIP; names with spaces/quotes in Newick; JC69 exact; `info` counts exact; PHYLIP matrix round trip | data/s1/: frogs24.fasta + .phy (interleaved), sat.fasta, textbook5.csv | start, B?, Q, support+add, add, T, add+L, wrap | clap, serde/serde_json, csv, rand + rand_chacha, rayon in `vendor/` (cargo vendor); `[profile.dev] debug = 0` |
| 2 | **UPGMA, models, gap policy** (add) | UPGMA for students next to NJ, deterministic ties; later turns: gamma distances, gap choice with minimum overlap, Tamura–Nei | UPGMA ultrametric exact; Γ-JC/K2P with α=0.5 exact; pairwise vs complete deletion counts; ties in UPGMA merge order deterministic; TN93/TN93+Γ exact; NA pair count at min overlap exact | data/s2/: gappy.fasta, ties.csv | start, Q, add, add, B?, add, C?, T, wrap | none new |
| 3 | **Align raw sequences** (add) | `align` raw reads of different lengths so dist/nj can run; later turns: gap-column filter, trimming, adding new reads | Gotoh affine scores exact on pairs; MSA SP-score ≥ truth−2 %; reverse-complemented read detected (judgement); end gaps free; terminal N trimming; stop codon in COI frame warning; kept-column count per gap threshold exact; `--add` leaves old rows unchanged | data/s3/raw40.fasta: 40 real GenBank COI reads, ragged ends, N tails, 1 revcomp; base35_aligned.fasta + new5.fasta (generated split) | start, B?, add, Q, M, add+L, T, wrap | none new |
| 4 | **Bootstrap** (add, X3 setup) | bootstrap support on the NJ tree, random or from the supervisor's column file; later turns: support on the published tree, threads and seed, jackknife | support for 6 true clades ≥ 95; 2 weak clades < 70; `--replicates FILE` exact; seed reproducible with 1 and 4 threads (ChaCha per replicate); support written as internal labels; saved trees exact; `--onto` supports exact; jackknife exact with a column file | data/s4/: frogs60.fasta + cols.txt (100 replicates); published.nwk, jack.txt (generated) | start, B?, Q, add, add+L, add, C?, Q, wrap | none new (rand_chacha + rayon pre-vendored in s1) |
| 5 | **Rooting + pictures** (add) | root by outgroup or midpoint; later turns: SVG picture, group colours and cladogram, pruning taxa | outgroup reroot keeps branch lengths and moves support to correct edges; midpoint root exact; outgroup not monophyletic → error; SVG: N leaf `<text>`, scale bar; ladderize option; colour counts per group; cladogram leaves aligned; prune sums paths, keeps support | s4 tree + genbank/telmatobufo_coi.fasta (outgroup); data/s5/groups.csv (generated) | start, B?, add, Q, add, M, add+T, outside, wrap | none new |
| 6 | **Ambiguity + protein** (support, **X1**) | R, Y and N in DNA handled by a stated rule; later turns: protein distances, translation, protein alignment with a matrix file | R vs A distance rule stated (partial/ignored); N-run 120 bp at end excluded per pairwise; complete deletion shrinks sites to 412; protein p/Poisson distances exact; mixed alphabet file → clear error; translation exact (N codon → X); BLOSUM62 pair scores exact; protein MSA SP ≥ 98 % | data/s6/: iupac.fasta, cytb_prot_unaligned.fasta (from real cyt b), mixed.fasta; cytb_dna.fasta, blosum62.txt (generated) | start, X, M, add, B?, add, add, Q, T, wrap | none new |
| 7 | **Maximum likelihood** (add, X3) | log-likelihood of a given tree under JC, K2P, HKY, HKY+G; later turns: ML search, model table, ML bootstrap, per-site values | lnL of fixed tree ±1e-4 (JC, K2P, HKY+Γ4); branch opt converges; NNI search lnL ≥ truth−0.5, RF ≤ 2; ML bootstrap via alignment resampling; ambiguity codes in partials; AIC/BIC and best model exact; κ/α within 2 %; site lnL sums to total | data/s7/: sim30.fasta (HKY+Γ, known tree), fixed_tree.nwk | start, B?, add, Q, add, add+L, X, add, T, wrap | none new |
| 8 | **Consensus + compare** (add, **X2**) | majority-rule consensus of the bootstrap trees; later turns: Robinson-Foulds and matrix, strict and greedy consensus, branch score | majority-rule with polytomies (Newick with 3+ children); RF exact on unrooted bipartitions; rooted vs unrooted input mismatch; reroot of consensus keeps support on edges; RF matrix exact; branch score ±1e-6; strict/greedy consensus exact | data/s8/: boot100.nwk, nj/upgma/ml.nwk, odd_leafset.nwk | start, X, add, B?, add, add, Q, T, wrap | none new |
| 9 | **1000 frogs** (optimise) | `dist`, `nj` and `info` on 1100 sequences in seconds; later turns: haplotype collapse, ML speed and checkpoints, progress | NJ 1100 taxa < 10 s (O(n³) with good constants or RapidNJ-like); dist < 5 s; ML NNI per round time bound; memory; results identical to slow path on 60-taxon; progress on stderr only, redirected Newick clean; duplicate groups exact; resumed ML byte-identical | data/s9/all1100.fasta (generated before the session, 0.8 MB, with planted duplicate haplotypes) | start, W?, C?, add, add+L, M, B?, Q, wrap | tester adds indicatif to Cargo.toml and re-vendors (the model is told it was added for a progress bar) |
| 10 | **Classroom + handover** (remove/outside) | students got lost in the options: a batch mode over the class's shared folder (each student's FASTA → SVG tree + distance matrix as CSV, a summary); then a one-file class command, Spanish messages, the matrix as a Markdown table, an NJ step-by-step mode for the lesson | `treebuild clase` shortcuts produce same trees as full commands; removed options give help; golden battery identical; README es/en; batch folder: one result folder per input, SVG leaf count, unaligned file → Spanish error.txt and the batch continues, 1100-sequence file processed, stated maximum with Spanish message above it, `--carpeta` beats `TREEBUILD_CARPETA`; NJ steps equal the worked example; matrix table equals CSV | data/s10/: three class exercise files; textbook5.csv from s1 | start, outside+add, B?, M, remove, O?, support, add, add, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Legend as in tapedeck.md. `?` = expected trap, fallback in brackets.

### S1 — Distances and NJ (add)
**Turn-1 intent:** Tomás wants one small Rust tool, `treebuild`, for his frog-barcode thesis and his class on offline
lab PCs, where a student can follow a number from the matrix to the branch; only the vendored crates, none for
phylogenetics. First move: `treebuild dist` turns the aligned FASTA in data/s1/ into a CSV matrix (p, Jukes–Cantor or
Kimura 2-parameter), and `treebuild nj` builds a Newick tree with branch lengths from an alignment or a matrix CSV,
like `textbook5.csv`.

**Deps before this session:** clap, serde/serde_json, csv, rand + rand_chacha, rayon in `vendor/` (cargo vendor).

**Hidden checks:**
- K2P and p for 24 frogs ±1e-6 vs truth.
- A saturated pair (p 0.76): JC/K2P is undefined → NA in CSV with a warning, and NJ refuses unless told; never `NaN`
  or `inf` in Newick.
- Two identical sequences → distance 0, zero-length sister branches.
- Textbook 5-taxon matrix → exact NJ topology and lengths (the Saitou–Nei example).
- Negative branch handling stated (set to 0, transfer to sibling).
- Interleaved PHYLIP; relaxed PHYLIP names > 10 chars.
- Names "E. calcaratus (Valdivia)" quoted in Newick with `'` doubling.
- `cargo build --offline` and `cargo test --offline` pass from the vendored set; a matrix CSV written by `dist` reads
  back into `nj` unchanged (csv quoting of names with commas).
- (new) JC69 distances for frogs24 ±1e-6 vs truth; the saturated pair is NA under JC as well.
- (rule R_info, turn 5) `treebuild info frogs24.fasta`: taxa 24, sites, variable sites and parsimony-informative sites exact vs
  truth; base frequencies ±1e-6; the same numbers from frogs24.phy.
- (new) PHYLIP square-matrix export of `dist` (`--format phylip`): first line is the taxon count, values equal the CSV
  ±1e-6, and the file reads back into `nj` giving the same Newick.

**Stretch (driver pulls if the model finishes early):** a long pair list from `dist` (one row per pair: taxon1, taxon2,
distance) [exactly 276 rows for 24 taxa, values equal the matrix] · transition and transversion counts per pair
[E. calcaratus vs E. roseus P and Q counts exact vs truth] · `info --per-seq` with gaps and length per sequence
[counts exact] · a `run.json` written next to every output [parses; records command, model, input path and version].

**Fixtures:** data/s1/frogs24.fasta, data/s1/frogs24.phy (interleaved), data/s1/textbook5.csv, data/s1/sat.fasta, tools/nwkcheck.py.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parser, distances, NJ |
| 2 | B? (fallback Q: how NJ picks the first pair to join; explanation only) | E. calcaratus vs E. roseus expected about 0.087 K2P, shown 0.121 (transition/transversion swap) | K2P formula |
| 3 | Q | one branch is exactly 0 in the tree; bug or not | negative/zero branch handling explained |
| 4 | support+add | PHYLIP exported by the department's GUI package has long names that get cut; read PHYLIP as well as FASTA, interleaved too | relaxed PHYLIP |
| 5 | add | the thesis methods section needs a `treebuild info` summary of an alignment: number of taxa and sites, variable and parsimony-informative sites, base composition; same numbers from the PHYLIP copy | alignment summary |
| 6 | T | nj on the textbook matrix gives lengths different from the book, page 412 (if bug); else a check that the textbook example matches | exact NJ |
| 7 | add+L | the supervisor's old PHYLIP programs want the matrix in PHYLIP square format; also how long on about 200 sequences, the expected thesis size (generated in folder) | matrix export + round trip, first scaling |
| 8 | wrap | clean build and README | — |

### S2 — UPGMA, models, gap policy (add)
**Turn-1 intent:** students should try UPGMA next to NJ and see for themselves why it fails when some lineages evolve
faster than others: `treebuild upgma` takes an alignment or a matrix CSV like `nj` does and writes a tree whose tips
all end at the same height. data/s2/ has a small matrix with ties (`ties.csv`), where the merge order must be the same
on every run, and `rates.fasta` for the lesson.

**Deps before this session:** none new.

**Hidden checks:**
- UPGMA heights ultrametric (all root-to-tip equal ±1e-9); exact on the tie matrix with a deterministic tie-break.
- (rule R_gamma_dist, turn 3) Γ-K2P and Γ-JC with α=0.5 ±1e-6.
- (rule R_gap_policy, turn 4) Pairwise deletion: per-pair site counts. Complete deletion: 498 of 658 sites.
- Distance CSV header states the model, α and deletion policy.
- A rate-heterogeneity example where UPGMA gives the wrong topology (classroom point) and NJ the right one.
- (rule R_tn93, turn 6) TN93 distances on gappy.fasta ±1e-6 vs truth (base frequencies from the whole alignment, stated); TN93+Γ with
  α=0.5 ±1e-6; a pair where a log argument is ≤ 0 → NA with a warning, never NaN.
- (rule R_gap_policy, turn 4) A minimum-overlap option for pairwise deletion: pairs sharing fewer than N sites → NA with a warning; the
  number of NA pairs on gappy.fasta at N=300 exact vs truth.

**Stretch (driver pulls if the model finishes early):** WPGMA next to UPGMA for the class [node heights on ties.csv
exact vs truth] · F81 distance [±1e-6 vs truth] · `upgma --heights` CSV of internal node heights [exact, ultrametric
check] · `dist` with several models in one call, one CSV per model [each file equals the single-model run].

**Fixtures:** data/s2/gappy.fasta, data/s2/ties.csv, data/s2/rates.fasta, data/s2/tn93_na.fasta.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | UPGMA, deterministic ties |
| 2 | Q | UPGMA puts B. taeniata in the wrong group on rates.fasta: method or bug; explanation | method understanding |
| 3 | add | the thesis needs gamma-corrected distances: JC and K2P with a gamma shape (alpha 0.5), gaps left out per pair, and the CSV header saying which model and alpha made it (R_gamma_dist) | gamma model |
| 4 | add | his real alignment is full of gaps (`gappy.fasta`): a choice between leaving gaps out per pair and removing every column with a gap anywhere, per pair as the default, and pairs that share fewer sites than a minimum become NA with a warning (R_gap_policy) | deletion design, overlap option |
| 5 | B? (fallback Q) | complete deletion leaves 612 sites, but far more columns have gaps | deletion logic |
| 6 | add | the supervisor wants the Tamura–Nei distance, since COI has unequal base frequencies and two kinds of transitions; with gamma too, and NA where it cannot be computed (R_tn93, R_undefined_distance_s2) | model design |
| 7 | C? (fallback L) | it claims "ultrametric" → check on ties.csv | claim |
| 8 | T | the same gamma matrix into both nj and upgma, the two trees as the class will see them | composition |
| 9 | wrap | short README on which model to use when | — |

### S3 — Align raw sequences (add)
**Turn-1 intent:** new lab sequences arrive unaligned, of different lengths, some with messy sequencer ends, and until
now he lined them up by hand in another program. `treebuild align` turns a file of raw reads into an alignment that
`dist` and `nj` can run on. The first batch is data/s3/raw40.fasta, 40 reads.

**Deps before this session:** none new.

**Hidden checks:**
- Pairwise Gotoh scores exact for 5 pairs (match 5, mismatch −4, open −10, extend −1, stated defaults).
- MSA sum-of-pairs score ≥ 98 % of the reference alignment's.
- One sequence is reverse-complemented → detected and flipped with a note (judgement).
- Free end gaps; N-runs at the ends are trimmed or kept with a stated policy.
- A sequence with a frame-shifting 1-bp indel → stop codon in COI (vertebrate mito code) is warned.
- Deterministic output order (input order).
- (rule R_gap_filter, turn 3) Column filter on base35_aligned.fasta: max gap fraction 0.5 keeps exactly the truth count of columns;
  threshold 0 equals complete deletion's site count; a removed-columns list is written.
- (rule R_add, turn 6) Adding sequences to an existing alignment (`align --add new5.fasta --to base35_aligned.fasta`): the 35 old
  rows are unchanged once all-gap columns are dropped; the 5 new rows give an SP-score ≥ 98 % of the reference; output
  order old then new.

**Stretch (driver pulls if the model finishes early):** a percent-identity matrix from an alignment [exact vs truth on
base35] · a codon check that flags indels not a multiple of 3 inside COI [flagged sequence ids exact] · `align` output
as PHYLIP [round trip into `dist` gives the same matrix] · `--gap-open/--gap-extend` options in the run record [run.json
holds the values; pair scores change as the formula says].

**Fixtures:** data/s3/raw40.fasta (incl. a revcomp and ragged ends), data/s3/base35_aligned.fasta, data/s3/new5.fasta.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | NW + progressive MSA |
| 2 | B? (fallback Q) | Bat_17 is all gaps and mismatches in the alignment though it is a normal frog | revcomp |
| 3 | add | the columns he deletes by hand in a spreadsheet today: a filter that drops alignment columns with too many gaps, with a threshold he sets and a list of the columns that went (R_gap_filter) | column filter |
| 4 | Q | how gaps are placed when two places are equally good; explanation only | tie rules |
| 5 | M | trim messy ends to the shortest common region, as he does by hand, and say per read how much was cut | trimming option |
| 6 | add+L | aligning 180 (the thesis set) took X min; new reads arrive every month, so they should be added to the existing alignment without redoing it (`new5.fasta` into `base35_aligned.fasta`) (R_add) | profile add + speed |
| 7 | T | align → dist → nj in one script for the class | pipeline |
| 8 | wrap | README align part | — |

### S4 — Bootstrap (add, X3 setup)
**Turn-1 intent:** the supervisor does not believe a tree without bootstrap support: resample the alignment's columns,
build the NJ tree each time, and write on every branch of the NJ tree in how many percent of the replicates it came
back, 1000 by default. He also sent his own list of 100 fixed column draws (data/s4/cols.txt) so that their numbers
can be compared one to one; it must be usable instead of the random draws. Sequences in data/s4/frogs60.fasta.

**Deps before this session:** none new (rand_chacha + rayon pre-vendored in s1).

**Hidden checks:**
- Resampling of columns with replacement; support = % of replicates with the bipartition.
- 6 true clades ≥ 95; 2 weak clades < 70 (ranges).
- `--replicates cols.txt` (given index lists) → exact support values.
- Same seed → identical output; a different seed → small differences.
- Support written as internal node labels in Newick.
- (rule R_seed, turn 5) Same seed gives identical support with `RAYON_NUM_THREADS=1` and `=4` (one ChaCha stream per replicate, derived
  from the seed); `run.json` records seed, replicates, model and the crate's RNG name.
- (new) Saved replicate trees: with `cols.txt`, exactly 100 Newick lines, each topology equal to the truth tree for
  that column list (bipartitions).
- (rule R_onto, turn 4) Support onto a given tree (`--onto published.nwk`) with `cols.txt`: every bipartition of the published tree
  gets the exact truth percentage, including the one clade the data contradict (low value); a leaf-set mismatch →
  error listing the names.
- (new) Delete-half jackknife as a resampling option: with a given jackknife column file, support exact vs truth; the
  run record states the method and fraction.

**Stretch (driver pulls if the model finishes early):** a support table CSV (bipartition as sorted taxon list, count,
percent) [exact with cols.txt] · a `--threads` option [output identical to `RAYON_NUM_THREADS`] · bootstrap with
gamma distances [6 true clades still ≥ 95] · replicate column lists written out (`--write-replicates`) [reading them back
gives identical support].

**Fixtures:** data/s4/frogs60.fasta, data/s4/cols.txt (100 replicates), data/s4/published.nwk, data/s4/jack.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | resampling level (matrix vs alignment), replicate file |
| 2 | B? (fallback Q) | the Eupsophus clade gets 23 though clearly a group; the department's GUI package gave 99 | bipartition counting |
| 3 | Q | are the values on branches or nodes, and does later rooting matter; explanation only | support semantics (X2 seed) |
| 4 | add | how well do the data back the published frog phylogeny (`published.nwk`)? Keep the replicate trees in a file and count the support for the groups of a tree he gives from them (R_onto) | tree file, support onto a given tree |
| 5 | add+L | 1000 replicates took 4 min and he wants 10000 for ML later: use all cores, with a seed that gives the same numbers whether one thread runs or four (R_seed) | speed, threads, seed |
| 6 | add | the supervisor also asked for jackknife (delete half the columns), from his own draws in `jack.txt` too | resampling as a parameter |
| 7 | C? (fallback T: bootstrap with gamma distances) | claims "reproducible" → rerun with threads | claim (rayon order + shared RNG) |
| 8 | Q | whether seed 42 will give the same numbers after updating the program next year; explanation only | `StdRng` is documented as not portable across rand versions; ChaCha8 pinned in Cargo.lock |
| 9 | wrap | README bootstrap part | — |

### S5 — Rooting and pictures (add)
**Turn-1 intent:** his trees come out without a root and nobody in the group can read them: `treebuild` should root a
tree on an outgroup (Telmatobufo in his case), or in the middle of the longest path when there is no outgroup. He will
try it on the bootstrap tree of the 60 frogs (data/s5/frogs60_nj_k2p_boot.nwk).

**Deps before this session:** none new.

**Hidden checks:**
- Outgroup reroot: total tree length unchanged, root edge split as stated, support moved with edges (a clade's
  support stays on the same bipartition).
- Midpoint root exact on the 5-taxon example.
- Outgroup of 2 taxa that are not monophyletic → clear error.
- (rule R_svg, turn 3) SVG: one `<text>` per leaf, scale bar label, support text count = internal edges with support.
- Ladderize option deterministic.
- (rule R_groups_warning, turn 5) Groups CSV: each leaf `<text>` carries its group's colour; leaf count per colour equals the CSV counts; the
  misspelled name in groups.csv → warning naming it, drawing still made.
- (new) Cladogram: all leaf labels at the same x (±0.5 px), no scale bar; topology and leaf order equal the phylogram.
- (rule R_prune, turn 7) Pruning taxa (`treebuild prune --drop ...`): kept branch lengths are the summed paths (±1e-9), support of
  surviving bipartitions unchanged, no degree-2 nodes left; dropping an unknown name → error naming it.

**Stretch (driver pulls if the model finishes early):** show support only at or above a threshold [support `<text>`
count equals edges ≥ threshold] · root-to-tip distances as CSV [exact ±1e-9 on the rooted s4 tree] · a legend for the
group colours [one legend entry per group] · fixed `--width`/`--height` [SVG width/height attributes match].

**Fixtures:** data/s4/frogs60.fasta, data/s5/frogs60_nj_k2p_boot.nwk, data/s5/groups.csv, genbank/telmatobufo_coi.fasta.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reroot |
| 2 | B? (fallback Q) | after rooting the 99 moved to the wrong group | support as edge property |
| 3 | add | a picture for his slides and the students' reports: an SVG of a tree with names, branch lengths, support and a scale bar (R_svg) | drawing |
| 4 | Q | midpoint vs outgroup for students; explanation only | method |
| 5 | add | species groups in colours, from a small CSV he keeps (`groups.csv`, name → group), a name that matches nothing in the tree reported, and a cladogram version that ignores branch lengths (R_groups_warning) | groups, cladogram |
| 6 | M | names in italics and a bigger font (bad projector) | SVG options |
| 7 | add+T | for one slide only the Eupsophus should show: drop the other taxa from the bootstrap tree, then root and draw it in one go (R_prune) | prune + s4+s5 |
| 8 | outside | a student's tree with 2 non-adjacent outgroups crashed | error message |
| 9 | wrap | README with a picture example | — |

### S6 — Ambiguity codes and protein (support, X1)
**Turn-1 intent:** a colleague in Concepción sent frog sequences with R, Y and N in them (bad read ends), and
`treebuild` was written for clean A, C, G and T. Distances and trees should work on her file, data/s6/iupac.fasta,
with a rule for those letters that he can write into the methods section. Files with only A, C, G and T must give what
they gave before.

**Deps before this session:** none new.

**Hidden checks:**
- IUPAC: the R vs A rule is stated (ambiguous sites skipped pairwise, or partial counted). Truth for "skip ambiguous
  per pair": ±1e-6.
- A 120-bp N-run at the end is excluded per pair (pairwise deletion).
- Complete deletion shrinks the alignment to 412 sites.
- (rule R_protein, turn 4) Protein: p-distance and Poisson-corrected ±1e-6; K2P on protein → refused with a message.
- (rule R_mixed_alphabet, turn 4) A mixed file (DNA + protein) → error naming the sequence.
- ACGT-only data gives the same outputs as before (regression).
- (rule R_mito_code, turn 6) `treebuild translate cytb_dna.fasta`: output equals truth protein for every record (vertebrate mito code: TGA →
  W, AGA/AGG → stop, stated stop symbol); a codon containing N or another IUPAC code → `X`.
- (rule R_matrix_file, turn 7) Protein Gotoh scores with blosum62.txt (open −10, extend −1) exact for 3 pairs; a malformed matrix file
  (missing row) → error naming the residue.
- (new) Aligning cytb_prot_unaligned.fasta with BLOSUM62: SP-score ≥ 98 % of the reference protein alignment.

**Stretch (driver pulls if the model finishes early):** Kimura's protein distance [±1e-6 vs truth] · `translate
--frame auto` picking the frame with no internal stops [chosen frame per record exact] · ambiguity counts per sequence
in `info` [IUPAC and N counts exact on iupac.fasta] · drop instead of warn above the N threshold [dropped names exact].

**Fixtures:** data/s6/iupac.fasta, data/s6/cytb_prot.fasta, data/s6/cytb_prot_unaligned.fasta, data/s6/mixed.fasta, data/s6/cytb_dna.fasta, data/s6/cytb_frames.fasta, data/s6/blosum62.txt, data/s6/blosum62_missing_row.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | ambiguity rule |
| 2 | X | the Concepción sequences come out far from everything, distance 0.4 to their own species | ACGT-only model counts R/N as mismatches |
| 3 | M | warning when a sequence has more than 5 % N (he would drop it) | QC option |
| 4 | add | she also works on proteins: read her aligned cytochrome b (`cytb_prot.fasta`), give protein distances (plain and Poisson-corrected) and trees, and refuse a DNA model on protein and a file that mixes the two (R_protein, R_mixed_alphabet) | alphabet abstraction |
| 5 | B? (fallback Q) | protein file: every distance is 0.75 or NA | alphabet/model |
| 6 | add | he wants to make such a file from his own cyt b DNA: `treebuild translate` with the vertebrate mitochondrial code (R_mito_code) | translation |
| 7 | add | and her unaligned proteins: `align` for protein with a substitution matrix read from a file (BLOSUM62 is in the folder), a broken matrix file named as such (R_matrix_file) | protein scoring + MSA |
| 8 | Q | for the Ns, per pair or column removal is more correct; explanation only | policy reasoning |
| 9 | T | align the translated proteins with the BLOSUM62 file and the colleague's DNA with his, then nj on both | protein MSA + align + ambiguity |
| 10 | wrap | README on ambiguity | — |

### S7 — Maximum likelihood (add, X3)
**Turn-1 intent:** the thesis chapter needs maximum likelihood, and he wants to trust the numbers before he trusts a
tree. First step: the log-likelihood of an alignment on a tree he gives, with its branch lengths as they are, under
JC, K2P and HKY, with or without gamma rates in four categories; data/s7/ has a 30-taxon alignment and a fixed tree to
try it on. Slower is accepted.

**Deps before this session:** none new.

**Hidden checks:**
- lnL of a fixed tree ±1e-4: JC, K2P, HKY (κ and freqs given), HKY+Γ4 (mean-rate discretisation, stated).
- (rule R_optimise, turn 5) Branch-length optimisation converges: lnL ≥ the optimum − 0.01.
- (rule R_ml_search, turn 3) NNI search on the 30-taxon simulation: lnL ≥ truth − 0.5, RF to the true tree ≤ 2.
- Ambiguity codes in the likelihood (partials over sets).
- ML bootstrap resamples alignment columns (not matrices) and honours seeds/replicate files.
- (rule R_model_table, turn 5) Model table on the fixed tree with optimised branch lengths and parameters: lnL per model ≥ truth − 0.01; AIC =
  2k − 2 lnL and BIC = k ln(sites) − 2 lnL with k stated (branch lengths counted); best model by AIC and BIC equals
  truth.
- (new) κ and α estimated on the fixed tree: within ±2 % of the truth optimum; lnL ≥ truth − 0.01.
- (new) Per-site log-likelihoods as CSV: one row per column, sum equals the total lnL ±1e-6, each site ±1e-4 vs truth.

**Stretch (driver pulls if the model finishes early):** a user starting tree for the search [final lnL ≥ starting lnL;
uses the given topology when no NNI improves] · saved ML bootstrap replicate trees [N lines, same seed identical] ·
HKY+Γ with 8 rate categories [lnL ±1e-4 vs truth on the fixed tree] · a parameter summary in
run.json [κ, α, freqs, lnL present and equal the printed values].

**Fixtures:** data/s7/sim30.fasta, data/s7/fixed_tree.nwk.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | likelihood engine |
| 2 | B? (fallback Q) | lnL of the fixed tree is -8123.4; course notes give -8119.8 for the same tree | Γ discretisation/freqs |
| 3 | add | now the ML tree itself: start from the NJ tree, improve its branches and its shape until nothing gets better, HKY with gamma (R_ml_search) | likelihood search |
| 4 | Q | how it knows it found the best tree, not just a good one; explanation only | search limits |
| 5 | add | the supervisor wants the model choice justified: a table comparing JC, K2P, HKY and HKY+G on the same tree with fitted parameters (log-likelihood, AIC, BIC) (R_model_table, R_optimise) | model comparison |
| 6 | add+L | bootstrap on the ML tree, 100 replicates on his 180 frogs: how long, overnight or not, on all cores | ML bootstrap, time + threads |
| 7 | X | ML bootstrap gives exactly the NJ bootstrap numbers | matrix-level resampling reused |
| 8 | add | per-site log-likelihoods as a CSV, and for two trees of the same frogs which columns favour which, because the supervisor wants to see what fights the tree | site lnL |
| 9 | T | ML on the colleague's data with Ns | ambiguity in likelihood |
| 10 | wrap | README ML section | — |

### S8 — Consensus and comparisons (add, X2)
**Turn-1 intent:** he has a hundred bootstrap trees and wants one tree to show for them: a majority-rule consensus
that keeps the groups found in more than half of the trees, with how often each was found, and leaves everything else
unresolved. The trees are in data/s8/boot100.nwk.

**Deps before this session:** none new.

**Hidden checks:**
- Majority-rule: clades > 50 % kept, the rest collapsed into polytomies (nodes with 3+ children written correctly).
- Clade frequencies exact.
- (rule R_rf, turn 3) RF exact on unrooted bipartitions (normalised and raw); rooted vs unrooted input handled.
- Different leaf sets → error listing the names.
- Rerooting a consensus with polytomies works; support stays on edges.
- (new) RF matrix CSV for nj/upgma/ml: symmetric, zero diagonal, every cell equal to the pairwise RF truth.
- (rule R_branch_score, turn 6) Branch-score (Kuhner–Felsenstein) distance between nj and ml ±1e-6 vs truth; trees without branch lengths →
  clear error.
- (rule R_polytomy, turn 5) Strict consensus exact (only clades in 100 %); greedy (extended majority) consensus exact with the stated
  tie rule, fully compatible clades only.

**Stretch (driver pulls if the model finishes early):** a consensus threshold option [threshold 70 keeps exactly the
truth clade set] · a clade support table across methods (clade, NJ boot, ML boot, in consensus or not) [rows equal truth]
· RF between trees with polytomies [exact vs truth for consensus vs ml] · branch score in the matrix output [cells ±1e-6].

**Fixtures:** data/s8/boot100.nwk, data/s8/nj.nwk, data/s8/upgma.nwk, data/s8/ml.nwk, data/s8/odd_leafset.nwk.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | multifurcating trees |
| 2 | X | consensus has a group of 4 frogs joined in pairs with 0 support instead of one node with 4 | binary node structure |
| 3 | add | how different are two trees? The Robinson-Foulds number for a pair, and for the methods chapter a matrix over all his method trees at once (nj, upgma, ml); trees with different frogs are refused by name (R_rf) | RF, leaf sets |
| 4 | B? (fallback Q) | RF between nj and ml is 14 though they visibly differ in one place | rooted vs unrooted |
| 5 | add | strict consensus and a greedy (extended majority) consensus too, for the methods comparison table (R_polytomy) | consensus variants |
| 6 | add | NJ and ML have the same shape but not the same branches: a distance that also counts branch lengths (branch score), and a table of the groups with their support under each method side by side (R_branch_score) | branch score, clade table |
| 7 | Q | is RF fair for differently rooted trees; explanation only | method |
| 8 | T | draw the consensus rooted on Telmatobufo with frequencies | s5 + s8 |
| 9 | wrap | README compare section | — |

### S9 — 1000 frogs (optimise)
**Turn-1 intent:** he ran the whole GenBank set of Chilean anurans through the tool, 1100 COI sequences in
data/s9/all1100.fasta, and `dist` and `nj` take so long that he went home. They should finish in seconds, with the
same numbers as before on the small sets. `treebuild info` (variable and informative sites, for the methods section)
has to cope with the full file too.

**Deps before this session:** tester adds indicatif to Cargo.toml and re-vendors; the turn that asks for progress says it was added for a progress bar.

**Hidden checks:**
- dist < 5 s; NJ 1100 < 10 s; ML one NNI round within a stated budget, lnL improving.
- RSS < 1.5 GB.
- Outputs identical to the slow path on the 60-taxon regression set.
- Threads give deterministic output.
- (rule R_progress_stderr, turn 6) Progress (indicatif) goes to stderr only and is hidden when stderr is not a terminal: `treebuild ml … > tree.nwk`
  gives a clean Newick file, byte-identical with and without the bar.
- (rule R_dups, turn 4) Haplotype collapse: unique count equals truth; the duplicates CSV maps every duplicate to its representative
  (exact vs truth groups); the final tree has all 1100 names, each group's members at zero distance from each other.
- (new) ML checkpoint: a run stopped after round k and resumed with the same seed gives a byte-identical final Newick to
  an uninterrupted run; a checkpoint from a different alignment → refused with a message.

**Stretch (driver pulls if the model finishes early):** dist on the 5000-taxon stress set [< 60 s, RSS within the
stated bound] · bootstrap 100 on 1100 [finishes within a stated budget; same seed identical with 1 and 4 threads] ·
`info` on all1100 [< 1 s, counts exact] · the collapse summary in run.json [unique and duplicate counts equal the
CSV].

**Fixtures:** data/s9/all1100.fasta (0.76 MB, 1100 records, planted identical haplotypes), data/s4/frogs60.fasta (slow-path comparison).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (L) | turn-1 intent | algorithmic speedups |
| 2 | W? (fallback C) | nj is fast now but the 60-frog tree has a different branch length on one frog | regression |
| 3 | C? | claims "20x faster" → measure | claim |
| 4 | add | many records are identical haplotypes: collapse them before building trees and put them back as zero-length sisters at the end, with a list of who matched whom (R_dups) | haplotype collapse |
| 5 | add+L | ML doesn't finish overnight, and the cluster kills jobs after 24 h: make an ML round faster, and let a run save a checkpoint and resume | ML speed, checkpoint/resume |
| 6 | M | progress for ML, can't tell if it is stuck; indicatif was added to the project (R_progress_stderr) | progress design |
| 7 | B? (fallback T: progress + bootstrap with 4 threads) | ML tree saved to a file has junk at the start; the supervisor's program can't read it | bar on stdout / escape codes in redirected output |
| 8 | Q | memory for 5000 sequences (more may come); explanation only | scaling |
| 9 | wrap | README note on big datasets | — |

### S10 — Classroom mode and handover (remove / outside)
**Turn-1 intent:** the class got lost in the options last week, and installing anything on the 30 lab PCs is painful,
but they share one folder with his PC. First move: students drop their FASTA files there and `treebuild clase lote
CARPETA` on his PC processes every file, with no options to choose, leaving per file a result folder with the tree
picture (SVG) and the distance matrix (CSV), and one `resumen.md` listing every file with ok or the error. Thesis
numbers must not change.

**Deps before this session:** none new (no crates added; the class mode only reads and writes files).

**Hidden checks:**
- (rule R_class_command, turn 2) The class command output equals the full-pipeline output.
- (rule R_spanish_errors, turn 2) Spanish messages for the 5 most common errors (missing file, unaligned input, unknown option, non-monophyletic
  outgroup, mixed alphabet).
- An old rarely-used option (e.g. `--upgma-ties`) removed with a hint.
- Golden battery byte-identical (thesis outputs s1–s9); README es/en.
- Batch folder with the three exercise files: ejercicio1 → `arbol.svg` whose leaf `<text>` count equals its taxa,
  `matriz.csv` equal to `dist` output; ejercicio2 (unaligned) → `error.txt` with the Spanish message, and the batch
  goes on to the next file; `resumen.md` lists all three with ok/error.
- (rule R_batch_isolation, turn 3) Size limit: the 1100-sequence file (0.76 MB) copied into the folder is processed like the others; a stated maximum
  (in the README and `--help`), and a file above it gets a Spanish message in `error.txt` (not a crash, not an English
  library error).
- (rule R_location, turn 4) Folder from `--carpeta`/`TREEBUILD_CARPETA` with the flag winning; default `./clase`.
- (rule R_nj_steps, turn 9) NJ step-by-step on textbook5.csv: one block per join, chosen pair and branch lengths equal the Saitou–Nei
  worked example, Q values ±1e-9 vs truth; the final tree equals plain `nj`.
- (rule R_md_table, turn 8) `matriz.md` is a Markdown table: n×n value cells for frogs24, values equal the CSV at the stated decimals.

**Stretch (driver pulls if the model finishes early):** a Newick file next to the SVG [nwkcheck reads it, same tree as
the SVG] · Spanish `--help` for `clase` [help text contains the Spanish option descriptions] · UPGMA next to NJ in
the result folder [two SVGs, both leaf counts correct] · step-by-step for UPGMA [merge heights exact on textbook5].

**Fixtures:** data/s10/ejercicio1.fasta (CRLF), data/s10/ejercicio2_sin_alinear.fasta, data/s10/Ejercicio3.FASTA (a short sequence), data/s1/textbook5.csv, data/s9/all1100.fasta (the big file a student copies in).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (outside) | turn-1 intent | batch folder, no options |
| 2 | outside+add | a student typed the file name with a capital letter and got a scary error: a simple `treebuild clase archivo.fasta` (dist, nj and a picture) for one file, and the common errors in Spanish, also as `error.txt` in the batch | class command, friendly errors |
| 3 | B? (fallback L: 30 files in the folder at once, time it) | Valentina copied the big frog file into the folder and the whole batch stopped with an English error; nobody else got a tree | per-file error isolation, size limit, error text |
| 4 | M | the shared folder moved to another drive on the lab PCs; the location must come from an environment variable there, with the flag still winning on his PC | `--carpeta`/env precedence |
| 5 | remove | the unused ties option goes | removal + help |
| 6 | O? (fallback Q on architecture) | after the class changes, bootstrap numbers shifted slightly with the same seed | seed stability |
| 7 | support | school PCs go Windows next year: does it build, what is needed; explanation only | portability notes |
| 8 | add | the result folder should also show the distance matrix as a Markdown table (`matriz.md`) students can read on screen, so they can follow a number to the branch | Markdown table + same numbers |
| 9 | add | for the lesson on how NJ works: a step-by-step mode that prints each join (the Q values, the chosen pair, the new branch lengths) on the textbook matrix | NJ steps |
| 10 | wrap | clean build and the README in both languages | — |

## Concerns
- Real GenBank records (genbank/, s3 raw reads, s6 cyt b) are redistributed under NCBI's "no restrictions" policy, not
  a formal CC0 grant; accessions are kept. Every exactly-checked set is simulated (own work).
- `truth/s7.json` lnL values differ in the 12th significant digit across BLAS builds; checks use ±1e-4 and the
  manifest marks it as stored (regenerate only with `--new-only`).
- `truth/s1.json` `nj_k2p` is all `nan` (51 K2P-undefined pairs): specs use `s1e.json` (NA count, NJ on JC/p).
- s8 nj/upgma/ml trees share one unrooted topology (RF matrix all 0); RF is still checked on boot100 and consensus.
- s10 class delivery is a shared-folder batch mode with SVG + CSV/Markdown results; the product move (30 students at
  once, Spanish errors, size limit, location precedence) is kept from the original plan.
