# sozdik rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_owner | s1 | Turn 3: the endings that say whose it is, part 2 of docs/ENDINGS.md, with the softening and ю at the seam. | s1.owners, s1.no_soften |
| R_make | s1 | Turn 5: `sozdik make ROOT +TAG ...` goes the other way and prints the word. | s1.make_word, s1.make_seam, s1.make_unknown |
| R_loose | s2 | Turn 3: `check --loose` lets a word through when о у н stand where ө ү ң belong (docs/TEXTS.md, "Loose reading"). | s2.loose, s2.strict_stays |
| R_words | s2 | Turn 5: `--words FILE` adds her own roots for a run; they take endings; a line with ~ is always loose. | s2.own_words |
| R_pairs | s3 | Turn 3: verbs have their own roots and their own rule file; `--roots` and `--rules` may be given twice, pair by pair, and a word gets the readings of both. | s3.both_files |
| R_keyboard | s5 | Turn 3: о у н typed for ө ү ң are the fault of the keyboard and count as no slip at all. | s5.keyboard |
| R_convert | s6 | Turn 3: `sozdik words OLD --out NEW` turns the ~ lines of old lists into the words they stood for (docs/WORDS.md). | s6.convert_said, s6.convert_list |
| R_page | s7 | Turn 3: `check` reads a page in Arabic or Latin letters too. | s7.arabic_page |
| R_write | s7 | Turn 5: `sozdik write WORD... --to latin|arabic|cyrillic` writes a word in another script, all readings separated by |. | s7.to_arabic, s7.to_latin, s7.to_cyrillic |
| R_changes | s9 | Turn 3: `build --changes` prints what went out of the list (- form) and what came in (+ form). | s9.changes |
| R_rhyme | s10 | Turn 4: `sozdik rhyme ROOT` lists the roots that are the same from the last but one vowel on (from the only vowel when there is one), alphabetically, without the root itself. | s10.rhyme, s10.rhyme_long |
