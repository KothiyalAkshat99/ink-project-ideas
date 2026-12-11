# qpcr — asset set

Persona mapping: `samples/data/sN/` is placed into the project as `data/sN/`.

Hana's instrument exports, as she would copy them off the lab PCs: one folder per batch, CFX file names as CFX
Maestro / CFX Manager write them (`<date> <run title> -  Quantification Amplification Results_SYBR.csv`), plate maps she
types herself, design and study files. Everything is **generated** (no real lab data exists that we could use, and
instrument raw exports are proprietary per vendor), in the real export layouts described in the instrument manuals
and seen in public example files.

- Total: 4.4 MB, 233 files (samples 2.9 MB / 214 files, truth 1.5 MB / 17 files) after the 2026-12-07 enrichment
  (before: 2.6 MB, 117 files).
- Licence: generated for this project, no third-party material.
- Generator: `gen/gen_qpcr.py` (stdlib + numpy), seed 7.
  `python3 -I gen/gen_qpcr.py --out samples/data --truth truth` (≈ 9 s; `--no-enrich` writes only the
  pre-2026-12-07 set, byte-identical to before).
  Scale set (committed 2026-12-11): `python3 -I gen/gen_qpcr.py --bulk 200 --out samples/data/s10 --truth truth`
  → `samples/data/s10/s10_bulk/` (200 plates + maps + study.txt, 4.8 MB, ≈ 2 s, byte-identical reruns) and
  `truth/truth_s10_bulk.json`.
- Check keys: `python3 -I gen/flat_truth.py .` writes `truth/flat_checks.json` (per-well Cq, efficiencies, Tm, format
  Cq under simple keys; the per-plate truth files use export file names, which contain dots, as keys). Add `--bulk-melt 200` for melt exports of the bulk plates (s10
  stretch: melt curves in the RDML; +≈ 8 MB, separate RNG stream, the amplification files stay identical).
- Python used here: 3.12 venv with numpy 2.x (re-verified 2026-12-07 with Python 3.14 / numpy 2.3.5: identical bytes) (any numpy ≥ 1.26 gives the same output for a given seed: only
  `default_rng` normal/uniform draws are used).

## Model (what the truth means)
Per well: `N[c+1] = N[c]·(1 + E·max(0, 1 − N[c]/Nmax))`, RFU = background (380–520) + drift·cycle + gain·N + Gaussian
noise (σ 4 RFU). N0 is set from a designed Cq. **`true_cq`** in truth = crossing of the noise-free, baseline-free
curve with the declared reference threshold **200 RFU**, linearly interpolated in log space (cycles 1-based).
Per-gene efficiencies (`EFF`), base Cq, Tm and designed log2 fold changes per treatment (`L2FC`) are in the
generator and repeated in truth files; UBI drifts with treatment on purpose (least stable reference for geNorm).

## Files

| Files | Purpose (sessions / checks) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `s1/` 3 CFX amplification CSVs + `map1–3.csv` | s1 Cq: preamble (`Run Started,03.11.2026 09:14:02`, CFX Manager 3.1) on plates 1 and 3, none on plate 2; B7 bubble spike +800 RFU at cycle 17 (true Cq 24.33); H2 drift 3 RFU/cycle; C5 early amplifier (Cq 12.43); no-amp wells (H11/H12 NTC, G9 dropout, D4); E10 evaporated (low plateau); F6 hook curve; A1 noisy baseline; map2 uses `A01` ids; a sample name with a comma (quoted); map1 lacks D12 although the run has a curve; CRLF | gen_qpcr.py | generated | 112 KB | `gen_s1` |
| `s2/` 4 plates + maps | s2 replicates: drop-one outlier (2 agree within 0.3), spread-flag-all, single valid well (SD blank), quadruplicate with Grubbs outlier (plate 3), NTC late dimer Cq 36.8 low plateau, NTC contamination Cq 27.9 (TAS14, plate 2), NRT within 5 cycles (gDNA) and far NRT, late (>35) triplicate | gen_qpcr.py | generated | 116 KB | `gen_s2` |
| `s3/` 2 plates + maps + `design.txt` | s3 ΔΔCq: ACT reference, 3 groups × 3 bio reps; "Mild d5 R3" ACT wells all failed (excluded with message); design lists "Seve d5 R4" that is on no plate | gen_qpcr.py | generated | 72 KB | `gen_s3` |
| `s4/` 6 standard-curve plates + maps | s4: 7-point 1:4 series in triplicate per assay; truth slopes/E: A 100.5 %, B 89.8 %, C 103.9 %, D (most-dilute point SD ≈ 1.1 → R² 0.993 with it), E (top point inhibited → ≈ 120 % with all points), F 94.1 %; unknowns incl. one outside range; NTC | gen_qpcr.py | generated | 100 KB | `gen_s4` |
| `s5/` 30 study plates + maps + `study.txt`; first 6 plates also have `Melt Curve RFU Results` CSVs | s5 multi-plate study: per-plate gain 0.8–1.25 and run offset (±0.35 cycles, corrected by triplicate IRC wells per assay); plate 9 drifted baseline; plate 17 has no IRC; plate 23 one no-amp well. s6 melt: Tm per assay ±0.05; dimer peak at 74 °C with 15 % height in NTCs (NCED1, TAS14) and two plate-2 wells; 3 % noise bump at 77.5 °C on plate 4 (must not be called a peak); plate 3 has non-uniform temperature steps (0.5 °C then 0.3 °C) | gen_qpcr.py | generated | 928 KB | `gen_study(30, melt_plates=6)` |
| `s7/efficiencies.csv` | s7 Pfaffl inputs (per-assay E) | gen_qpcr.py | generated | 1 KB | `gen_s7` |
| `s8/` QuantStudio xlsx ×3, LC480 text, 384-well xlsx, FAM/HEX duplex CFX pair + `duplex_map.csv` | s8 instruments: own zip+XML xlsx writer (shared strings, sparse rows, some Rn stored as text); `QS5_drought_d7_EU.xlsx` decimal comma; `qs_old.xlsx` has sheet "Raw Data" and `<dimension ref="A1"/>` (openpyxl read-only returns 1 row, normal mode 1,127); LC480 latin-1/CRLF long format, `SamplePos` "A1" for the first 48 wells then index numbers, fluorescence ÷100; 384-well plate rows A–P × 24; duplex: one CFX file per fluorophore, two targets per well | gen_qpcr.py | generated | 388 KB | `gen_s8` |
| `s9/design_joris.txt` | s9: trailing space in a group name (line 9), duplicate sample id (line 14), CRLF, a sample "Col-0 & dreb2<ko> d10 R1" (HTML escaping in s10) | gen_qpcr.py | generated | 1 KB | `gen_s9` |
| `truth/truth_s1…s9.json` | per well: sample, target, role, dye, efficiency, designed and true Cq, planted flags; per plate gain/offset/IRC flags; melt peaks; std-curve slopes; rules stated for s2 | gen_qpcr.py | generated | 812 KB | — |
| `s2/exclude.csv` | s2 (new): manual exclusions `plate,well,reason`: plate1 C5 (quoted reason with a comma), plate2 A11, plate4 J4 (row J not on a 96 plate → error naming J4 and line 4) | gen_qpcr.py | generated | 134 B | `enrich_s2` |
| `s2_plate5/` 1 plate + `map5.csv` | s2 (new) wide-matrix blanks + Grubbs stretch: extra sample Severe d3 R4 (EF1a only; its 3 DREB2 wells no template) → blank cells; quadruplicate Ctrl d3 R2 × EF1a with G 1.487 (dropped at α 0.05, kept at 0.01); stage when T6 asks for more plates | gen_qpcr.py | generated | 16 KB | `gen_s2_plate5` |
| `s3_days/` 2 plates + maps + `design_days.txt`, `design_days_genotype.txt`, `design_days_nocontrol.txt` | s3 (new) day-matched calibrator: plate1 ACT+DREB2, plate2 ACT+NCED1; days 3 and 7, 2 bio reps; control drifts with day (DREB2 +0.9, NCED1 −0.7 cycles at d7) so pooled ≠ day-matched; dreb2 knock-down line on day 7 only in the genotype design (stretch); the nocontrol design lacks the d7 controls (error naming day 7) | gen_qpcr.py | generated | 59 KB | `gen_s3_days` |
| `s4_v2/` 6 plates + maps | s4 (new) unknowns: every v1 well column byte-for-byte plus 9 new wells → 6 unknown samples per plate in triplicate (Unk ctrl/severe/mild/rewatered in range, Unk late below LOD, Unk undiluted above the top standard 1e6 copies) | gen_qpcr.py | generated | 80 KB | `enrich_s4` |
| `s5_v2/` 31 plates + maps + `study.txt` | s5 (new) coverage + IRC QC: the 30 v1 plates with 3 triplicates left out (P10 Cont d3 R2 × P5CS, P14 Seve d5 R1 × NCED1, P27 Cont d10 R1 × AREB1) + P31 re-run (Seve d3 R1 × ACT/EF1a/UBI/DREB2, run offset +1.30 → `irc_offset`, one UBI IRC well +0.8 → `irc_spread`); no melt files | gen_qpcr.py | generated | 635 KB | `gen_s5_v2` |
| `s6/` 6 melt exports + `assays_tm.csv` | s6 (new) melt set for P01–P06 (amplification files + maps stay in `s5/`): tm_shift +1.5 °C at P01 E3 (DREB2) and P05 E6 (TAS14); shoulder +1.0 °C (35 %) at P06 E9 (LEA); dimers and the 3 % bump as in v1; P03 steps 0.5 then **0.2** °C; assays_tm.csv leaves AREB1 out | gen_qpcr.py | generated | 215 KB | `enrich_s6` |
| `s8_v2/` 3 QS xlsx, 384 xlsx, LC480 text + `_results.txt`, 4 quadrant maps, duplex FAM/HEX + `Run Information.csv` + map, `core_facility_booking.csv` | s8 (new): v1 raw data unchanged plus metadata rows (`Experiment Run End Time` as Excel serial, software version) and a Results sheet with instrument CT (`Undetermined` for no-amp; comma text in the EU file); qs_old keeps `<dimension ref="A1"/>`; LC480 `Run Date: 12/4/2026 10:02:31 AM` line + Cp (2nd-derivative-max) export; `plate384_q1–q4.csv` (quadrant 2 B3 → C6); duplex regenerated with HEX 4× dimmer, 5 % FAM→HEX crosstalk, FAM-only control well B8; a non-qPCR CSV for `inspect` | gen_qpcr.py | generated | 391 KB | `enrich_s8` |
| `truth/truth_s1…s9_enrich.json` (9 files) | new truth only, the old truth files are unchanged (see Enrichment 2026-12-07) | gen_qpcr.py | generated | 692 KB | `enrich_*` |

## Generated at session time (not stored)
- s10: `--bulk 200` → 200 plates (≈ 6 MB of CSV) + truth. 200 plates is the persona's "year of plates"; a
  10-minute-to-under-60-s speed-up is measurable on 4 vCPU.
- The s9 "final study" is the s5 set plus `design_joris.txt`; the session staging copies the s5 plates.

## Staging into a project
From 2026-12-07 (no qpcr session had run yet): `data/s2/` ← `s2/` (incl. exclude.csv; `s2_plate5/` added when she
asks for several plates), `data/s3/` ← `s3/` + `s3_days/`, `data/s4/` ← `s4_v2/`, `data/s5/`, `data/s7/`, `data/s9/`
study plates ← `s5_v2/`, `data/s6/` ← `s6/` + the P01–P06 amplification files and maps from `s5/`, `data/s8/` ←
`s8_v2/`. The v1 folders stay for reference and byte-identity.

Hana keeps the exports in `data/` inside her project (gitignored for the bulk set; the small per-session folders
are < 1 MB and may be tracked). `data/sN/` ← `samples/data/sN/` (s6 ← the melt CSVs and their
amplification files from `s5/`). truth/ never goes into a project.

## Known gaps
- Real instrument files carry more sheets/columns (e.g. QuantStudio "Results", "Multicomponent"); only the parts the
  sessions read are modelled. CFX `.pcrd` binary run files are not produced (Hana exports CSV).
- Truth Cq values follow the declared reference method (fixed threshold 200 RFU on the noise-free curve); hidden
  checks use the tolerances in the idea file (±0.15 adaptive, ±0.05 pinned).

## Enrichment 2026-12-07
Additive extension for the enriched idea (new `(new)` checks and stretch lines). Every pre-existing file in samples/
and truth/ is byte-identical (116 sha256 verified); new inputs are new folders/files, new truth is in
`truth_sN_enrich.json`. Implementation: `simulate()` now also keeps the noise-free parts on the well object and every
generator registers its plates in `REG` (no RNG use); `enrich_*` functions read those and draw only from new streams
`np.random.default_rng(20261207 + k)`. Two runs give identical trees (diff -r).

New truth keys (per file):
- s1: per plate `no_amp`/`low_plateau`/`hook` lists + `flag_counts`, margins, per well true baseline slope/intercept,
  plateau ratio, hook fall, SDM cycle; `curves` for B7, H2, C5 (noise-free and raw minus true baseline, 40 cycles).
- s2: QC per plate × assay (used/dropped/flagged/no-amp/manual, NTC + NRT verdict, late count) for limits 0.5 and 0.3,
  dropped-well lists for both, `borderline_groups`, exclusion results, Grubbs table and both quadruplicates,
  wide matrix (5 plates) with blank cells.
- s3: reference fold changes for the v1 d5 set (calibrator control/mild/severe), per-bio-rep ΔCq table, excluded
  log (Mild d5 R3, plate2, ACT wells B4–B6); s3_days day-matched, pooled (contrast), genotype × treatment × day,
  vs WT control, error text for the nocontrol design.
- s4: per assay points table (mean, SD, fitted, residual, used + reason), fits (used/all × replicate/means) with
  slope/intercept SE, LOD, range, dynamic range, unknowns (designed copies, quantity from the fits, status, margin).
- s5: coverage missing (3 never measured + 4 TAS14 d5 combos only on P17 without IRC), multi-plate combos
  (Seve d3 R1 × DREB2 on P07 + P31), IRC QC per plate × assay, flagged plates, gains + relative gains.
- s6: per well components, apparent Tm, expected Tm, flags, second-peak Tm/height, FWHM; per plate × assay summary.
- s7: geNorm M (all and drought-only, stepwise), exclusion order, V2/3 + recommendation, NF (3 and 2 references,
  two calibrator conventions), normalised target RQs; for s5_v2 (primary) and s5_v1.
- s8: per file format/wells/plate size/dyes/cycles/instrument/software/ISO date (+ Excel serial), instrument CT/Cp
  and their difference to true_cq, quadrant mapping, duplex (HEX Cq at the 50 RFU dye threshold and at 200,
  crosstalk control).
- s9: Welch t/df/p/CI95 per gene × day (severe vs control) for ΔΔCq-ACT and Pfaffl-3-refs, BH over all days and
  over day 10; s5_v2 and s5_v1.

Hand-checked (independent code: numpy polyfit, closed forms, published tables):
- s4 A_DREB2 used-point replicate fit: slope −3.3112, E 100.45 %, R² 0.99989 (polyfit on truth_s4.json true_cq).
- s3 v1 DREB2 severe d5 log2FC 2.8317 by hand from plate-1 true_cq (truth: 2.832).
- Grubbs critical n=4: 1.4812 (α 0.05) / 1.4962 (α 0.01) = published table values 1.481 / 1.496.
- own t CDF vs closed forms (df 1, 2) to 1e-15 and vs numeric integration at df 1.85 (p 0.072866) to 2e-9.
- geNorm v1: M ACT 0.20580, EF1a 0.22233, UBI 0.28716, V2/3 0.09295 (numpy reimplementation, same numbers).
- Excel serial of 2026-12-02 14:31:07 = 46358.604942 (datetime difference from 1899-12-30).
- s1 E10 plateau ratio 0.450 (plateau_frac 0.45 by construction); F6 hook fall 11.6 %; every other amplifying well
  ≥ 0.97 plateau ratio and ≤ 0.5 % fall.

Idea-file numbers that do not match the data (truth follows the data):
- s1: evaporated well plateau is 45 % of the plate median (idea ≈ 40 %); `curves` ±1 RFU is below the export noise
  (σ 4) — compare raw_minus_true_baseline ±5 RFU or noise_free ±15 RFU; "flat wells within ±0.3 of 0" — flat-well
  drifts are uniform ±0.6, check against the per-well true slope instead.
- s2: the plate-3 Grubbs outlier (G 1.4992) is dropped at α 0.01 as well (stretch says kept); the 0.05/0.01 contrast
  is on s2_plate5. At limit 0.3 several groups sit within 0.05 of the limit (listed as borderline).
- s4: "true copy number ±3 %": the designed copies differ from the standard-curve quantity by up to ≈ 6 % (pipetting
  noise on the standards, extrapolated undiluted sample); check against `quantity_replicate_fit`. E_TAS14 Unk severe
  is 0.13 cycles inside the range once the inhibited top point is dropped (`borderline: true`).
- s5: the idea's "plate 22 PIP2 without IRC" is P17 (no IRC at all, TAS14 d5) and "plate 17 elevated baseline" is P09;
  there is no PIP2 gene. IRC offset vs the generator's run offset differs by up to 0.08 (IRC pipetting noise), so the
  ±0.05 check must use `irc_offset` (from true_cq), not `run_offset_designed_centered`. P25 is a genuine
  `irc_offset` plate (|1.10|) besides P31. Common threshold "±1 % of truth" has no method-free truth (stated).
- s6: P03 steps changed to 0.5 → 0.2 °C in s6/ (v1 used 0.3); the pre-existing shoulder check had no planted well
  before (now P06 E9).
- s7/s9: NF and target RQ depend on the calibrator convention (two given); M, V, t, p, CI do not. The idea's "4
  treatments" study has only control and severe (2 bio reps each), so Welch tests are n = 2 vs 2; 4 of 30
  comparisons are not testable in s5_v2 (one-replicate or no-IRC cells).

Not provided (no fixture needed or impractical): `--plates 1-10` and `--jobs N` identity checks (QA compares two
tool runs); s7 slope-SE propagation into the ratio SD (method-dependent; `efficiency_se_delta_method` per assay is in
truth_s4_enrich); s6 `--range` has no out-of-window peak (all data 65–95 °C); melt for all 30 study plates in s6 T6
(only P01–P06 have melt; `--bulk-melt` exists for s10).

**Realism pass 2026-12-11:** the CFX export preambles carry plausible serials (`Base Serial Number,CT019348`, `Optical Head Serial Number,785BR10467`) instead of the placeholder `CT0ZZ1234` / `780BR0000`; truth_s8_enrich follows.
