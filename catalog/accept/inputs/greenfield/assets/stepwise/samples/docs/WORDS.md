# In their own words

In the break they explain it to each other in Ewe, and it is right. Then they come back and write `repaet`. And since January we have two girls from Lomé, who think in French.

A file with words, one per line: the word of the language, `=`, theirs. `#` begins a note.

    say = gblɔ
    if = ne

* All words of docs/LANGUAGE.md and docs/OWN.md can be there, each one by itself: `is`, `not`, `give`, `back`, `for`, `each`, `length`, `of`, `times`, `dice`. Theirs is one word, built like a name. What is not there stays as it is. Two the same, or one of theirs that is another word of the language which still means something else: a mistake, place: theirs.
* A program says in its first line which words it uses: `words ewe.words`, the path beginning at the folder of the program. No quotes. Such a program understands only the new words (and the English ones that were not replaced); an English one that was replaced is an ordinary name.
* Everything works with it: the line `words` is no step but has number 1, mistakes say the words of the pupils (`Did you mean` `` `gblɔ` ``), `steps` says `yes` and `no` in their words. The rest of what `steps`, `tour` and `why` print stays English.
* `step translate FILE --words ewe.words --out NEW` writes the program with other words, `--words english` back into English. The first line is put in, changed or taken out. Notes, texts, names and blanks stay. If a name of the program is one of the new words: a mistake, place: the first time it is there; nothing is written.
