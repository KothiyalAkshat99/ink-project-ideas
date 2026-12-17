# beltworks rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_kitchen | s1 | Turn 3: the other machines, pot, steamer and table, with several kinds of fruit (docs/GARDEN.md, the table). | s1.party, s1.party_late |
| R_take | s1 | Turn 4: `take` and `turn`, with the bag (docs/DO.md). | s1.take, s1.take_said |
| R_save | s1 | Turn 5: `--save`, and going on from it (docs/GARDEN.md, Saving). | s1.bag, s1.save, s1.two_halves |
| R_tired | s2 | Turn 3: machines get tired after 200 things, `pet` (docs/SHARING.md, Tired). | s2.tired, s2.tired_late, s2.stroked, s2.stroked_said |
| R_files | s3 | Turn 3: gardens written by hand, what is wrong in one line (docs/COUNT.md, Files written by hand). | s3.no_such, s3.way, s3.stone, s3.outside, s3.twice, s3.word, s3.state, s3.letter, s3.nomap |
| R_keys | s3 | Turn 4: what Min-jun types is said back and nothing breaks. | s3.min_jun |
| R_diary | s4 | Turn 3: `--diary`, what happened at night (docs/AWAY.md, The diary). | s4.diary, s4.diary_party, s4.diary_box |
| R_wait | s4 | Turn 4: `wait` in a file as quick, `play --stats` (docs/AWAY.md, Waiting). | s4.wait, s4.wait_steps |
| R_stamp | s5 | Turn 3: `copy` and `stamp` (docs/STAMPS.md, Stamps). | s5.stamps, s5.stamps_said, s5.stamp_file |
| R_turned | s5 | Turn 4: `stamp NAME turned`. | s5.turned, s5.turned_said |
| R_tomorrow | s6 | Turn 3: undo after saving and loading (docs/UNDO.md, Tomorrow). | s6.tomorrow_corner, s6.tomorrow_twins, s6.tomorrow_kitchen |
| R_marks | s6 | Turn 4: names, `mark` and `back` (docs/UNDO.md, Names and marks). | s6.marks, s6.marks_said, s6.two_marks |
| R_good | s7 | Turn 3: `beltworks book FILE`, and bad books are refused (docs/BOOK.md, Is it a good book). | s7.good, s7.bad, s7.bad_refused |
| R_needs | s7 | Turn 4: `beltworks needs ITEM` (docs/BOOK.md, What do I need). | s7.needs_cake, s7.needs_rice, s7.needs_birthday, s7.needs_hen |
| R_all | s8 | Turn 3: `--all`, everything that helps. | s8.all_tuesday, s8.all_party, s8.all_halves |
| R_two | s8 | Turn 4: `--two`, the best two together. | s8.two_kitchen, s8.two_halves, s8.two_seoah |
| R_stamps | s9 | Turn 3: old stamps under the new book (docs/BOOK-2.md, Not only the garden). | s9.old_stamp |
| R_undo | s9 | Turn 4: undo of what was built before moving. | s9.undo_1, s9.undo_2, s9.undo_4, s9.undo_5, s9.undo_redo |
| R_several | s10 | Turn 3: things that need several kinds, paste and tteok. | s10.tteok, s10.paste, s10.tteok_narrow, s10.tteok_lived_in, s10.gives_up |
| R_cake | s10 | Turn 4: the strawberry rice cake. | s10.cake |
