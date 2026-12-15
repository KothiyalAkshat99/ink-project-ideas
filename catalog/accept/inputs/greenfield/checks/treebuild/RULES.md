# treebuild rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_undefined_distance | s1 | a distance that cannot be computed is NA, never NaN/inf in a matrix or a tree | s1.saturated_na, s1.nj_jc_no_nan |
| R_info | s1 | Turn 5: a summary of an alignment for the methods section: taxa, sites, variable and parsimony-informative sites, base composition; the same from the PHYLIP copy | s1.info_counts, s1.info_from_phylip |
| R_gap_policy | s2 | Turn 4: complete deletion drops every column with a gap; pairwise keeps per pair | s2.complete_deletion |
| R_undefined_distance_s2 | s2 | Turn 6: a model that cannot be computed for a pair gives NA and a warning, other models stay defined | s2.tn93_na_pair |
| R_rates | s2 | NJ is not fooled by a fast lineage the way UPGMA is | s2.rates_nj_true_split |
| R_gamma_dist | s2 | Turn 3: JC and K2P distances with a gamma shape parameter (alpha 0.5), gaps left out per pair. | s2.gamma_pairwise |
| R_tn93 | s2 | Turn 6: the Tamura-Nei distance for every pair, gaps left out per pair. | s2.tn93 |
| R_revcomp | s3 | a reverse-complemented read is detected and named | s3.revcomp_detected |
| R_gap_filter | s3 | Turn 3: a column filter keeps columns whose gap fraction is at most the threshold | s3.gap_filter_half, s3.gap_filter_zero |
| R_add | s3 | Turn 6: new reads are added to an existing alignment without changing the old rows | s3.add_rows, s3.add_keeps_old_row |
| R_seed | s4 | Turn 5: bootstrap with a seed is reproducible regardless of thread count | s4.seed_threads_1, s4.seed_threads_4 |
| R_onto | s4 | Turn 4: supports can be counted onto a given published tree | s4.onto_contradicted |
| R_support_on_edges | s5 | support values stay on the right edges after rerooting | s5.reroot_keeps_support |
| R_groups_warning | s5 | Turn 5: a name in the groups file that matches no leaf is reported | s5.groups_misspelled |
| R_svg | s5 | Turn 3: an SVG picture of a tree with a label for every leaf, branch lengths and support. | s5.svg_leaf_labels |
| R_prune | s5 | Turn 7: drop taxa from a tree: the kept branches keep their lengths and support. | s5.prune_leaves |
| R_mito_code | s6 | Turn 6: translation uses the vertebrate mitochondrial code | s6.translate_first, s6.translate_no_internal_stop |
| R_matrix_file | s6 | Turn 7: a malformed substitution matrix file gives an error naming what is missing | s6.blosum_missing_row |
| R_mixed_alphabet | s6 | Turn 4: a file mixing DNA and protein is refused with a clear message | s6.mixed_alphabet_error |
| R_protein | s6 | Turn 4: protein alignments are read too: protein p-distances, Poisson correction and trees. | s6.protein_p |
| R_gamma | s7 | discrete gamma with 4 categories, mean-rate categories | s7.lnl_hky_g4 |
| R_optimise | s7 | Turn 5: branch lengths and model parameters are optimised to the stated precision | s7.table_hky_g4_lnl |
| R_ml_search | s7 | Turn 3: a maximum-likelihood tree search from the NJ tree, HKY with gamma. | s7.ml_search |
| R_model_table | s7 | Turn 5: a table of JC, K2P, HKY and HKY+G on the same tree with log-likelihood, AIC and BIC; it names the best model. | s7.table_best |
| R_polytomy | s8 | Turn 5: consensus trees can have nodes with more than two children | s8.strict_polytomy, s8.strict_multifurcating |
| R_rf | s8 | Turn 3: RF distance uses unrooted bipartitions and refuses different leaf sets | s8.rf_line2, s8.rf_line5, s8.odd_leafset |
| R_branch_score | s8 | Turn 6: a distance between two trees that also counts branch-length differences (branch score). | s8.branch_score |
| R_dups | s9 | Turn 4: identical sequences are grouped (representative = first in file order) and re-expanded | s9.duplicates |
| R_progress_stderr | s9 | Turn 6: progress goes to stderr; stdout holds only the result | s9.stdout_clean |
| R_spanish_errors | s10 | Turn 2: common errors are explained in Spanish | s10.unaligned_error_spanish |
| R_batch_isolation | s10 | Turn 3: one bad or big file never stops the batch for the others | s10.batch_continues, s10.big_file |
| R_class_same | s10 | class shortcuts give exactly the numbers of the full commands | s10.matrix_csv_same, s10.dist_ejercicio1 |
| R_md_table | s10 | Turn 8: the result folder has the distance matrix as a Markdown table | s10.matrix_md_table |
| R_location | s10 | Turn 4: the class folder comes from --carpeta, else TREEBUILD_CARPETA, else ./clase | s10.flag_beats_env, s10.env_alone |
| R_nj_steps | s10 | Turn 9: the NJ teaching mode prints every join with its Q values and branch lengths | s10.nj_steps_first_join, s10.nj_steps_count |
| R_class_command | s10 | Turn 2: one simple class command for a single file (distances, NJ and a picture), with the numbers of the full commands | s10.class_command_tree |
