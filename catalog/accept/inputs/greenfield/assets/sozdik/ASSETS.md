# sozdik assets (more50 card #31)

Everything is own work (CC0): docs and notes hand-written, root lists, texts, rules and truth made by `gen/mkdata.py` with the
reference model `gen/sozref.py` (Python standard library, fixed seeds, no clock). No downloads. The noun endings, vowel harmony and the
letter tables for Cyrillic, Arabic and 1930s Latin Kyrgyz were compared with the public encyclopaedia articles on the Kyrgyz language
and its alphabets; truth follows `samples/docs/` only.

Regenerate: `python3 gen/mkdata.py .` from this folder (about 3 minutes; rewrites everything except docs/, notes/, check_inputs/tools/,
check_inputs/s10/ and gen/).

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | what Aizada wants, one doc per topic | the session that names it |
| `samples/roots/nouns.txt` (390 roots with meanings), `office.txt` (2,614) | dictionaries | s1, s5, s9 |
| `samples/rules/nouns.rules` | the noun endings in the rule language | s3 |
| `samples/texts/`, `words/`, `pages/`, `games/`, `notes/` | a class text, the weekly's list, a front page, schoolbook Latin, a scanned page, a game, messages | s2, s4-s10 |
| `check_inputs/s2` .. `s10` | texts, lists, unseen and faulty rule files, changed rules and roots, games | same |
| `check_inputs/tools/bigroots.py`, `chain_judge.py` | writes 60,000 made-up roots; replays a word-chain game by the rules | s5, s10 |
| `truth/` | expected output; `*_words.json`, `s3_positions.json` hold the words and places the specs were written from | all |
| `gen/` | generators and the reference model | never staged |
