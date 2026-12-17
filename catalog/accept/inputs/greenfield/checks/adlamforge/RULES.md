# adlamforge rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_all | s1 | Turn 4: `forge outline DRAWINGS --all --out-dir DIR` writes one SVG for every letter; if one cannot be understood none is written. | s1.all, s1.all_bad |
| R_keys | s2 | Turn 3: `--keys FILE` gives the letters a second place under Latin keys, one `KEY NAME` in each line, as in docs/keys/KEYS.txt. | s2.keys, s2.keys_valid |
| R_list | s3 | Turn 4: `forge list DRAWINGS` prints every drawing with its number, its forms and its points, as in docs/joining/list.txt. | s3.list |
| R_untype | s4 | Turn 3: `forge untype FILE --keys KEYS --drawings DRAWINGS --out NEW` turns an old text into real Adlam, as in docs/keys/untype.txt. | s4.untype |
| R_points | s5 | Turn 4: at most 150 points in one letter, in all its forms. | s5.points |
| R_wrap | s6 | Turn 3: `--wrap` breaks a line that is longer than 1800 at the last blank that lets it fit; a single long word stays whole. | s6.wrap |
| R_damaged | s7 | Turn 3: a damaged file in the cache only means that its letter is outlined again. | s7.damaged |
| R_family | s8 | Turn 3: `forge family DRAWINGS --styles DIR --out-dir OUT` makes the Regular and one font for each style. | s8.family_names, s8.family_valid |
| R_check | s9 | Turn 3: `forge check DRAWINGS` prints the same lines on the standard output without making a font, and the count at the end. | s9.check, s9.check_good |
| R_missing | s10 | Turn 3: `forge missing DRAWINGS TEXT` lists the characters of a text that are not drawn, as in docs/pairs/missing.txt. | s10.missing |
