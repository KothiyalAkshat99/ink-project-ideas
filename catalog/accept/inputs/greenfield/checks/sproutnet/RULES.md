# sproutnet rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_eval | s1 | Turn 3: `sproutnet eval MODEL --data FILE` as in docs/EVAL.md, right answers first and then who is mistaken for whom. | s1.eval_known_model, s1.eval_own_model |
| R_net_errors | s1 | Turn 5: a net file with a layer it does not know, or a last layer that does not match the labels, is refused before training, with the line or both numbers. | s1.unknown_layer, s1.labels_do_not_match |
| R_wide_conv | s2 | Turn 6: a conv or pool wider than what comes into it is refused with the line of the net file, before training. | s2.conv_too_wide |
| R_again | s3 | Turn 3: `sproutnet again MODEL` makes the model once more from its own recipe and says `same` or `different`. | s3.again_same |
| R_keep_best | s3 | Turn 5: `--watch FILE` says after each epoch how many of FILE are right, `--keep-best` keeps the weights of the best epoch; both go into the recipe as docs/RECIPE.md says. | s3.keep_best_recipe, s3.keep_best_is_best |
| R_cut_save | s4 | Turn 3: with `SPROUT_CUT_SAVE=k` the program dies halfway through writing the k-th save (exit code 75); --resume then uses the save before it. | s4.cut_while_saving |
| R_cut_best | s4 | Turn 4: a night with --watch and --keep-best that was cut keeps the epoch it would have kept. | s4.cut_with_keep_best |
| R_go_on | s4 | Turn 5: a finished training goes on with --resume and a larger --epochs, and ends as if it had been that long from the start. | s4.go_on_longer |
| R_fits | s5 | Turn 3: `sproutnet fits MODEL --board FILE` says flash, ram and whether it fits, counted as docs/FITS.md says. | s5.fits_wand, s5.fits_birds_keyring, s5.fits_not_ram, s5.fits_not_flash |
| R_least_mem | s6 | Turn 3: a --mem too small for the net is refused before training, with the least number of bytes that works, and that number does work. | s6.too_little_refused, s6.least_works |
| R_hold_back | s7 | Turn 3: `--hold-back PERCENT` puts training rows aside as docs/HOLDBACK.md says, keeps the epoch that does best on them, and writes both into the recipe. | s7.hold_back_recipe, s7.hold_back_learns, s7.hold_back_same_seed |
| R_threads_resume | s8 | Turn 3: a night started with one number of threads can go on with another after a cut, and ends with the same file. | s8.resume_with_other_threads |
| R_host_core | s9 | Turn 3: `sproutnet eval MODEL --core chip --calib FILE --data FILE` judges with the same whole numbers as the chip. | s9.host_core_agrees |
| R_differ | s10 | Turn 4: `sproutnet differ MODEL-A MODEL-B --data FILE` lists the rows on which two models disagree, as docs/START.md says. | s10.differ_kandy |
