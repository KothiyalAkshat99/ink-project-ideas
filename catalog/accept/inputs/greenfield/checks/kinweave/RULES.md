# kinweave rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_same | s1 | Turn 3: `kinweave same` joins two mentions, writes one line to decisions.txt as docs/DECISIONS.md says, and everybody joined to either is one person from then on; a join that puts two people of one paper into one person is refused, however far round. | s1.people_joined, s1.join_three, s1.join_refused, s1.refused_writes_nothing |
| R_person | s1 | Turn 4: `kinweave person FAMILY MENTION` shows every statement of every paper about a person, each with its paper, and the other spellings (docs/RECORDS.md, "person"). | s1.person, s1.person_village |
| R_note | s1 | Turn 6: `kinweave note` writes down a memory about somebody; it stands at the end of `person`. | s1.note |
| R_find | s1 | Turn 7: `kinweave find FAMILY "WORDS"` finds people by name although every clerk spelled differently: two words are the same when they are equal without capitals, accents, the letter h and doubled letters. Every word asked for must be in one mention, in any order. One line per person: ID, two spaces, name. | s1.find, s1.find_order |
| R_down | s2 | Turn 3: `kinweave down FAMILY MENTION` draws the descendants as docs/TREE.md says. | s2.down, s2.down_march |
| R_kin | s2 | Turn 5: `kinweave kin FAMILY A B` says in words what B is to A, and through whom (docs/TREE.md, "kin"). | s2.kin_aunt, s2.kin_greatniece, s2.kin_ancestor, s2.kin_brother, s2.kin_wife, s2.kin_nolink, s2.kin_village_1, s2.kin_village_2, s2.kin_village_3, s2.kin_village_4, s2.kin_village_5, s2.kin_village_6 |
| R_doubts | s3 | Turn 3: `kinweave doubts FAMILY` lists every contested or undecided fact (docs/DOUBTS.md). | s3.doubts |
| R_tree_belief | s3 | Turn 5: `up`, `down` and `kin` go by the believed father and mother, with ` ?` after a contested or undecided one (docs/DOUBTS.md). | s3.up_believed |
| R_trust | s3 | Turn 7: `kinweave trust FAMILY RECORD N` gives one paper a weight by hand (docs/DOUBTS.md). | s3.trust |
| R_spans | s4 | Turn 3: `why` and `doubts` weigh `born` and `died` as spans of days: the stretch the most weight can agree on is believed (docs/DATES-BELIEF.md). | s4.why_goolam, s4.why_rosalie, s4.why_span_1, s4.why_span_2, s4.why_span_3, s4.why_span_4, s4.doubts_span |
| R_oddities | s4 | Turn 5: `kinweave oddities FAMILY` lists only what no reading of the dates allows (docs/DATES-BELIEF.md, "What cannot be"). | s4.cannot_be, s4.cannot_be_none |
| R_index | s5 | Turn 3: the book ends with an index on pages of its own: the word `Names` and an empty line, then `NAME, PAGES` with every page that person has an entry on, in order of the last word of the name, then the whole name. | s5.index |
| R_living | s5 | Turn 4: the living keep their dates to themselves: somebody with no paper about a death whose last possible day of birth lies in the year Y-100 or later has only name and spouses in the book. Y is given with `--year Y`, 2026 if not. | s5.entries_twice, s5.living, s5.living_1990 |
| R_french | s5 | Turn 6: `--lang fr` writes the same book in French, words as in docs/BOOK-FR.md. | s5.french |
| R_quarrels | s6 | Turn 3: `kinweave quarrels FAMILY [--view NAME]` lists what is set aside in that view and why (docs/QUARRELS.md). | s6.quarrels_leela, s6.quarrels_anil |
| R_differ | s6 | Turn 5: `kinweave differ FAMILY A B "WHY"` writes down that two mentions are two people; refused while they are joined (docs/QUARRELS.md). | s6.differ_then_same |
| R_remark | s7 | Turn 3: `kinweave remark FAMILY RECORD "TEXT"`: words about a paper, shown under it in `why`, without any weight (docs/REMARKS.md). | s7.remark |
| R_without | s7 | Turn 5: `kinweave without FAMILY RECORD` shows what would be believed if that paper had never been found (docs/REMARKS.md). | s7.without_1, s7.without_2, s7.without_3, s7.without_4, s7.without_5 |
| R_call | s8 | Turn 3: `kinweave call FAMILY MENTION "NAME" "WHY"` settles what a person is called everywhere; the other spellings stay (docs/NAMES-2.md). | s8.call, s8.call_tree |
| R_journey | s8 | Turn 5: `kinweave spellings FAMILY NAME` follows one name through the papers, oldest first (docs/NAMES-2.md). | s8.journey, s8.journey_2 |
| R_again | s9 | Turn 3: `apart` also lists her own later decisions about either of the two, to be looked at again (docs/APART.md, "Look again"). | s9.apart_prints |
| R_undo | s9 | Turn 5: `kinweave undo FAMILY` takes back the newest decision that still counts, whatever it was (docs/APART.md, "Taking back"). | s9.undo, s9.undo_apart |
| R_answers | s10 | Turn 3: `--answers FILE` (letters separated by spaces or line ends) marks the paper of the same seed: `1. right` or `1. no, b` per question, then `7 of 10`. | s10.marked |
