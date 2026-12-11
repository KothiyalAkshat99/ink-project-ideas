# treebuild assets

Tomás's sequence folder: real GenBank downloads of the frogs he works on, plus his `data/` folder for each session. Every
data set that a hidden check measures exactly is **simulated on a known tree** (so the right answer is known);
the real sequences give him realistic raw material (ragged lengths, real divergences, a contaminated record).

Total ≈ 2.6 MB with the s9 set and his Newick checker (see MANIFEST.json for exact sizes and sha256). Python: numpy only — `python3 -I gen/gen_treebuild.py --new-only` (writes only the enrichment files; ≈ 6 min, the s7 ML optimisation dominates). A plain run (no flag) rewrites everything (seed 5) — see the s7.json note below.

**Real GenBank records (restored 2026-12-11, realism pass).** `samples/genbank/` is real NCBI GenBank data again (a
2026-12-11 clean-up had swapped it for simulated records; that is undone and `gen/sim_genbank.py` is gone). The raw
E-utilities output was fetched **once** on 2026-12-11 (`efetch.fcgi?db=nuccore&rettype=fasta&retmode=text&id=<exact
accession.version list from the committed files>` and `id=CM193616.1`) and is byte-identical to the files committed on
2026-12-07. The team keeps those originals outside the repo in the enrichment tools area, folder
`originals/treebuild/` (`eupsophus_coi.efetch.fasta` sha256 `6118f9c1…2294`, `batrachyla_coi.efetch.fasta` `9ef017f6…22bb`,
`eupsophus_cytb.efetch.fasta` `68dcb94b…f989`, `CM193616.1.fasta` `2a675da5…ca1d`; full hashes inside
`gen/genbank_local.py`). Rebuild without network:
`TREEBUILD_ORIGINALS=<tools area>/originals/treebuild python3 -I gen/genbank_local.py --originals "$TREEBUILD_ORIGINALS" --out samples/genbank`
(copies the three files, cuts CM193616.1:5466-6113 for the outgroup, checks every sha256). The four FASTA files are
committed (≈ 275 KB), so normal use never needs the originals.

Terms: GenBank data are distributed by NCBI without restrictions on use or redistribution; NCBI's disclaimer notes that
some submitters may claim patent, copyright or other rights in parts of the data, and NCBI makes no representation about
the data (none of these records is flagged). Accessions and submitters' isolate codes are kept in the headers; no
personal data. Sequences are **unmodified: no edits were needed**, because every trap the specs rely on is a genuine
property of these records:

| Trap | Real record(s) | Where it is checked |
|---|---|---|
| contaminated records | AY389150.1, AY389148.1, AY389146.1, AY389141.1 (Eupsophus insularis / vertebralis / calcaratus / nahuelbutensis cyt b, titled `UNVERIFIED_CONTAM` by GenBank) | s6 frame/translation judgement, cytb_frames excludes them |
| reading-frame variety | cyt b records start in different codon positions: MH378965.1 (E. emiliopugini) frame 2, MH301137.1–MH301155.1 and MK180950.1 frame 3, the AY389 records frame 1 | s6 translate / `--frame auto` (truth/s6e.json `frames`, `frame_auto`) |
| IUPAC ambiguity codes | COI: MK181445.1, MK181436.1, MK181423.1, JX203926.1 (E.), MK508391.1, JX203910.1 (Batrachyla) carry R/W/Y; cyt b MH301138.1 (E. roseus) carries K×3, M, W; many N calls | raw material; s6 IUPAC counts |
| non-triplet indel for the s3 codon check | read TM025_Batr_lepto = MK508452.1 (Batrachyla leptopus COI) aligns to the centre read with an internal 4-base indel | truth/s3e.json `codon_indel_flags` |
| distant outgroup | Telmatobufo venustus mitogenome CM193616.1, COI region 5466-6113 (≈ 79 % identity to Eupsophus COI) | s5 rerooting |


| File(s) | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| samples/genbank/eupsophus_coi.fasta (175 records, e.g. MK181498.1 … DQ502852.1) | s3 raw material, s9 "whole GenBank set" flavour, class exercises | NCBI nuccore via E-utilities: `esearch.fcgi?db=nuccore&term=Eupsophus[Organism] AND cytochrome oxidase subunit I[Title]&retmax=175`, then `efetch.fcgi?db=nuccore&rettype=fasta&id=…` | GenBank: NCBI places no restrictions on use or redistribution (some submitters may claim rights in parts; none flagged on these records); accessions kept in headers | 133 KB | downloaded 2026-12-07, unmodified; offline rebuild `gen/genbank_local.py` |
| samples/genbank/batrachyla_coi.fasta (137 records, MK508524.1 … JX203910.1) | same | same query with `Batrachyla[Organism]` | same | 99 KB | unmodified |
| samples/genbank/eupsophus_cytb.fasta (60 records, incl. 4 `UNVERIFIED_CONTAM` entries) | s6 protein set source; the contaminated records are a real-world judgement trap | same query with `cytochrome b[Title]` | same | 43 KB | unmodified |
| samples/genbank/telmatobufo_coi.fasta | s5 outgroup (Telmatobufo) | COI region cut from CM193616.1 (Telmatobufo venustus complete mitochondrial genome), coordinates in the header, located by best ungapped match (79 % identity) to an Eupsophus COI | same | 1 KB | `gen/genbank_local.py` (cut from the stored mitogenome) |
| samples/data/s1/frogs24.fasta, frogs24.phy (interleaved PHYLIP), sat.fasta, textbook5.csv | s1: K2P/p/JC exact, identical pair → 0 branch, saturated pair → NA, quoted taxon name `TM031 Eupsophus roseus 'Puyehue'`, textbook 5-taxon NJ | simulated HKY on a random tree (gen_treebuild.py) | own work | 40 KB | seed 5 |
| samples/data/s2/gappy.fasta, ties.csv | s2: Γ-K2P α=0.5, pairwise vs complete deletion, UPGMA ties, rate-stretched lineage | simulated | own work | 12 KB | |
| samples/data/s3/raw40.fasta | s3: 40 "new lab reads" = real GenBank COI with ragged ends, N tails, one reverse-complemented (TM018) | derived from the real downloads | as GenBank | 27 KB | |
| samples/data/s4/frogs60.fasta, cols.txt | s4: bootstrap support for known clades; 100 fixed replicate column lists | simulated | own work | 175 KB | |
| samples/data/s6/iupac.fasta, cytb_prot_unaligned.fasta, mixed.fasta | s6 (X1): R/Y codes, 120-bp N tails, protein from real cyt b (vertebrate mito code), mixed alphabet error | simulated + translated real data | own work / GenBank | 30 KB | |
| samples/data/s7/sim30.fasta, fixed_tree.nwk | s7: lnL of the fixed tree under JC / K2P / HKY+Γ4 to ±1e-4 | simulated HKY κ=6, π=(.27,.27,.16,.30), α=0.5, 900 sites | own work | 30 KB | |
| samples/data/s8/*.nwk | s8 (X2): 100 bootstrap trees, NJ/UPGMA/ML trees, an odd leaf set | simulated + reference NJ/UPGMA | own work | 70 KB | |
| samples/data/s2/rates.fasta, tn93_na.fasta (new) | s2: UPGMA misplaces B. taeniata on rates.fasta (8 named frogs, B. taeniata on a fast branch; NJ-K2P recovers the true tree); E. calcaratus vs E. roseus pair; F81 stretch. tn93_na: a pair whose TN93 purine log argument is ≤ 0 (NA + warning) while p/K2P stay defined | simulated (enrich_treebuild.py, numpy seed 2200, random.Random(2202)) | own work | 7 KB | |
| samples/data/s3/base35_aligned.fasta, new5.fasta (new) | s3 `(new)`: gap-column filter counts, `align --add` (35 old rows unchanged), percent identity, codon check | base35 = 35 rows of the reference alignment of raw40 (N tails trimmed, TM018 re-oriented), all-gap columns dropped; new5 = 5 raw40 reads unchanged (random.Random(3003)) | as GenBank | 27 KB | |
| samples/data/s4/published.nwk, jack.txt (new) | s4 `(new)`: `--onto` supports incl. one contradicted clade; delete-half jackknife | true tree with an NNI swap at its weakest clade; 100 × 329 sorted columns (random.Random(4004)) | own work | 135 KB | |
| samples/data/s5/groups.csv, frogs60_nj_k2p_boot.nwk (new) | s5 `(new)`: group colours (5 groups = 5 clades of the s4 true tree, one name misspelled), prune, root-to-tip | groups random.Random(5005); tree = reference NJ-K2P of frogs60 with cols.txt bootstrap % labels | own work | 4 KB | |
| samples/data/s6/cytb_dna.fasta, cytb_prot.fasta, cytb_frames.fasta, blosum62.txt, blosum62_missing_row.txt (new) | s6 `(new)`: translate (vert. mito code), protein Gotoh with a matrix file, malformed matrix error, protein MSA; `--frame auto` stretch | the 25 real cyt b records behind cytb_prot_unaligned, cut to their reading frame; cytb_prot = their correct translations; cytb_frames = 21 non-contaminant records as downloaded; BLOSUM62 written by the generator (NCBI layout, symmetry + diagonal asserted), copy without row W | GenBank / own work | 37 KB | |
| truth/s1e…s10e (new: s1e.json, s1e_pair_counts.csv, s2e*.json/csv, s3e*.json/fasta/csv, s4e.json + k2p boot/jack topologies + support tables, s5e.json, s6e*.json/fasta/csv, s7e.json + s7e_site_lnl_hky_g4.csv, s8e.json, s10e.json) | truth for every `(new)` and stretch check (keys listed below) | reference implementations in gen/enrich_treebuild.py | own work | ≈ 0.5 MB | |
| truth/*.json, truth/*.csv | exact distance matrices (p, JC, K2P, Γ-K2P, complete deletion), reference NJ/UPGMA Newick, true trees and clades, lnL values, Γ4 category rates (0.0334, 0.2519, 0.8203, 2.8944 for α=0.5), revcomp read id | reference implementations inside the generator (NJ with negative-branch rule, UPGMA with row-major tie rule, Felsenstein pruning) | own work | 88 KB | |

| samples/data/s9/all1100.fasta + truth/s9_true_tree_1100.nwk, s9_dup_groups_1100.csv, s9_info_1100.json | s9: 1100 records, 669 unique haplotypes in 209 groups (40 planted groups / 140 planted duplicates on top of natural ones) | simulated | own work | 0.76 MB | `python3 -I gen/gen_treebuild.py --bulk samples/data/s9/all1100.fasta --taxa 1100 --truth truth --dup-groups 40 --dups 140` (≈ 55 s, byte-identical reruns), committed 2026-12-11 |
| samples/tools/nwkcheck.py | every tree check: his Newick checker (leaves, splits with support and edge length, pair/root-to-tip paths, RF and branch score) | own work (stdlib) | own work | 9 KB | copy of gen/nwkcheck.py |

**Generated at session time (not stored):** Without `--dup-groups` the file is the pre-enrichment one. A 5000-taxon stress set uses `--taxa 5000` (≈ 3.5 MB, minutes).

**Gaps:** none blocking. s8e `branch_score_*` values leave out the terminal edge of the alphabetically first leaf
(the generator's `splits(trivial=True)` drops the size n-1 side); specs use the full value 0.046238 for nj–ml. Real GenBank records carry submitters' isolate codes, no personal data.

## Enrichment 2026-12-07

`gen/enrich_treebuild.py` (called from `gen_treebuild.py main()` after the original sessions; receives their in-memory
objects, so the seed-5 stream is untouched; every new random choice has its own seed). Regenerate in place with
`python3 -I gen/gen_treebuild.py --new-only` (original files go to a temp dir, only new files are written). Checks done:
all 39 pre-enrichment files keep their sha256; two full runs into scratch are byte-identical (BLAS pinned to 1 thread
in the generator header). **s7.json note:** a full run on this laptop differs from the stored s7.json in the 12th
significant digit of the three lnL values (BLAS/eig rounding between environments; ±1e-4 checks unaffected) — that
is why `--new-only` exists; never re-store s7.json.

New truth keys (files `truth/s<k>e*.json`):
- s1e: `info_frogs24` (taxa 24, sites 658, variable 648, informative 636, base counts/freqs + exact fractions; same from .phy), `per_seq`, `k2p_na_pairs` 51 / `jc_na_pairs` 0, `nj_jc`, `nj_p`, `sat_pair`, `pair_list_rows` 276; s1e_pair_counts.csv (P/Q counts, p/JC/K2P per pair).
- s2e: TN93, TN93+Γ(0.5), F81 matrices (CSV), `tn93_na_pairs_gappy` 0, `min_overlap_na_pairs` per N, `overlap_range` [502, 600], `tn93_na_fixture`, `ties_upgma_steps` / `ties_wpgma_steps`, `rates` (true/UPGMA/NJ trees, calcaratus–roseus P 35 / Q 16, K2P 0.0772, F81).
- s3e: N-trim per read, revcomp TM018, `kept_columns_by_max_gap_fraction` (0 → 510, 0.5 → 572, 1 → 660), `removed_columns_at_0.5`, `complete_deletion_sites` 508, `codon_indel_flags`, DNA Gotoh pair scores; reference alignment of all 40; percent-identity CSV.
- s4e: true-split supports (k2p/p/k2p+Γ), published-tree supports (contradicted clade 18 %), jackknife supports, support tables, replicate topologies (k2p).
- s5e: group counts (CSV vs drawn), misspelled name, pruned tree splits/lengths/supports, root-to-tip (true tree; midpoint-rooted NJ).
- s6e: frames, translations, ambiguous codons, frame-auto truth, protein pair scores (two gap conventions × end-gap modes), reference protein alignment, protein p/Poisson/Kimura CSVs, IUPAC/N counts, N>100 drop list.
- s7e: model table (JC −9701.2395, K2P −9219.1052, HKY −9149.0526, HKY+G4 −8638.7040; k 57/58/61/62; AIC/BIC; best HKY+G4 both), κ 6.190, α 0.494, per-site lnL CSV, HKY+Γ8 (given tree/true params and optimised).
- s8e: RF matrix, branch-score matrix (nj–ml 0.04547), strict/majority/≥70/greedy consensus, RF consensus vs ml, RF of each boot100 tree vs ml, clade table.
- s9 (session time): `s9_dup_groups_1100.csv`, `s9_info_1100.json`.
- s10e: NJ steps on textbook5 (exact Q matrices, ties listed), UPGMA steps.

Hand-checked: s10 step 1 Q(A,B) = 3·5 − 31 − 34 = −50, branch A = 5/2 + (31−34)/6 = 2, B = 3 (matches the s1 textbook Newick); tn93_na pair: 60 A↔G in 200 sites → purine argument 1 − 0.5·0.3/0.125 < 0 → NA, K2P = −½ ln 0.4 = 0.458145; s7 HKY+G4 AIC = 2·62 + 2·8638.7040 = 17401.408; s1 base counts sum 15792 = 24 × 658; TN93/TN93+Γ/F81 reduce to K2P/K2P+Γ/JC with equal frequencies (numeric test); the likelihood engine equals the original `lnl()` on the fixed tree (HKY+Γ4 and Γ8); the s7 optimum is reached again from a perturbed start (κ 12, α 0.25, branches ×2) to 1e-9.

Defects found in earlier assets (files left unchanged): s1.json `nj_k2p` is all `nan` (51 K2P-undefined pairs; correct answer is an NA error; NJ on JC/p in s1e); cytb_prot_unaligned.fasta was translated from offset 0 with a codon table that has AGA/AGG = R (not table 2), 21/25 records in the wrong frame with internal stops → use cytb_prot.fasta; nj/upgma/ml.nwk in s8 have the same unrooted topology (RF matrix all 0); gappy.fasta has no pair below 300 shared sites (NA count at N=300 is 0; 540–590 give 24–110); the s9 1100 set has many natural identical haplotypes, so with 40/140 planted the truth is 209 groups / 431 duplicates (669 unique). Skipped: the ML-bootstrap column of the s8 clade table (needs 100 ML searches, no fixture).
