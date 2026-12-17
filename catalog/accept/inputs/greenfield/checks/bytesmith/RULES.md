# bytesmith rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_local | s1 | Turn 4: names with @ that live from one label to the next, as in docs/source/local.txt. | s1.local, s1.local_wrong, s1.local_gone |
| R_macro | s2 | Turn 3: macros with values and their own @ names, as in docs/text/macros.txt. | s2.macros, s2.macro_wrong |
| R_include | s2 | Turn 4: `.include` and `.incbin`, as in docs/text/include.txt. | s2.include, s2.include_wrong |
| R_names | s3 | Turn 4: `bytesmith names` says what an object gives and wants, as in docs/objects/names.txt. | s3.names |
| R_tails | s4 | Turn 3: `.tails on`: `jsr` and `rts` become `jmp`, as in docs/branches/tails.txt (until s7). | s4.tails |
| R_convert | s5 | Turn 3: `bytesmith convert` makes a new source from an old one, remarks and all, as in docs/old/convert.txt. | s5.convert |
| R_dead | s6 | Turn 3: `link --dead` names what was left out, as in docs/banks/dead.txt. | s6.dead |
| R_list | s7 | Turn 3: `bytesmith tails` lists where one could do it by hand, as in docs/tails/list.txt. | s7.list |
| R_why | s8 | Turn 3: `build --why` says why each source was assembled again, as in docs/build/why.txt. | s8.why |
| R_where | s9 | Turn 3: `bytesmith where` for one address, as in docs/map/where.txt. | s9.where |
| R_tape | s10 | Turn 3: `bytesmith tape` writes the WAV file for the recorder, as in docs/squeeze/tape.txt. | s10.tape |
