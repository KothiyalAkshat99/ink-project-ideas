# Version 2: one word, several meanings

    \id 17
    \lx nelori
    \ps n
    \sn 1
    \ge path
    \gb rod
    \sn 2
    \ge custom way
    \gb kastom
    \dt 2026-09-01

Every entry has its senses, numbered from 1, each with its own `\ge` and `\gb`; one sense is written with its `\sn 1` too. `\nt`, `\mg`, `\dt`, `\cf` come after the last sense. A use is a number and a sense: `\li 4.1 1.1 22.1 17.2`; unknown is `0`. `notebook.txt` says `\v 2`.

Wherever a command takes the number of an entry, 17 means 17.1, and 17.2 works. `uses` has one heading for each sense: an entry with one sense is headed as before, others `17.2 nelori (n) custom way: 3 uses`; `uses 17` shows all senses, `uses 17.2` one.

## Older notebooks

Every notebook ever made opens, and every command works on it. Reading changes nothing. The first command that writes turns the whole notebook into version 2. `upgrade` does only that and prints `version 1 -> 2`, or `version 2 already`.

* **Version 1** is docs/NOTEBOOK.md. 17 becomes 17.1.
* **Version 0** is what I made in 2019, before I knew better: one file, `notes.txt`, and no numbers.

      # Lorevu 2019
      = nelori | n | path | rod
      = nelori/2 | n | custom way
      > walk.1 | Mataruvi epuma nelori/2. | mataruvi e- puma nelori/2 | The person comes the custom way.

  The first line is the name. `=` is an entry: word, part of speech, meaning, and Bislama if there is any. `/2` tells the second of two words that are spelled alike; it is not part of the word. `>` is a sentence: name, text, pieces, translation. Entries
  are numbered from 1 in the order of the file; the date is 2019-12-31 for all. `nelori/2` is an entry of its own, not a sense. Sentences go to texts by the part of the name before the point, and are numbered by the part behind it, three digits; the title of
  the text is that name with a capital. A piece that is no entry is unknown.

`join` takes notebooks of version 0 and 1 and writes version 2. Three of version 2 are for later: it says so, exit code 2.

## A new sense

`sense ID GE [--gb GB] --take REF:N,... [--date D]` adds a sense to the entry and moves the places, like `split`, and prints `sense 17.2: custom way, 3 places`. Without places it is `--take none`.

In the booklet the senses are numbered when there is more than one: `nelori (n) 1 path. Bis. rod. 2 custom way. Bis. kastom.`
