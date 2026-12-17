# plotfern rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_shapes | s1 | Turn 3: `shape NAME(...)`, shapes that call themselves, and `if ... else` as in docs/language/LANGUAGE.md. | s1.greca, s1.nested, s1.branches |
| R_round | s1 | Turn 4: `ring` is a regular polygon, `circle` is round to 0.05 mm whatever its size. | s1.round, s1.round_big |
| R_mistakes | s1 | Turn 6: a mistake is named with file and line on the error output, exit code 2, and no file is written. | s1.mistakes |
| R_fit | s2 | Turn 3: `fit 10` makes the whole drawing as large as it can be with 10 mm of empty paper around it, and puts it in the middle. | s2.fit |
| R_endless | s2 | Turn 5: a shape that calls itself more than 200 deep is a mistake at the line of the call. | s2.endless |
| R_edge | s3 | Turn 3: for the plotter everything outside the sheet is cut off exactly at the edge; the SVG still shows it. | s3.cut, s3.cut_outside, s3.cut_agaves |
| R_plan_plotter | s4 | Turn 3: `--plan` works for `fern hpgl` as well, so the file for the plotter has the short way. | s4.plotter_travel |
| R_unfit | s5 | Turn 3: `fern unfit OLD.fern --out NEW.fern` writes a sketch without fit that draws exactly what OLD drew. | s5.unfit_left, s5.unfit_middle, s5.unfit_right |
| R_once | s6 | Turn 4: `--once` leaves out what an earlier stroke of the same pen already draws on exactly the same line. | s6.once |
| R_parts_list | s7 | Turn 4: `fern parts FILE` prints one line per part: pens, strokes, length, as in docs/parts/PARTS.md. | s7.parts |
| R_back | s8 | Turn 3: `--back N` goes back N strokes before going on, so that pale strokes are drawn again; a finished job draws its last N again. | s8.back |
| R_reseed | s9 | Turn 3: `reseed PART N` grows a part anew; its moves, turns and pen stay; undo brings back the old growth with the strokes dropped by hand still missing. | s9.reseed_log, s9.reseed_undo |
