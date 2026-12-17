# Said once

g is in eleven files, as 9.8, as 9.81, and once as 10. "Xoogga" is spelled in three ways.

* `shared/facts.txt`: lines like in a kind, `fact g 9.8 m/s2`. In a kind: `use g`. Then it is as if the line were there, at this place.
* `shared/words.txt`: `word force en force so xoogga`: a name, then the English, then ` so ` and the Somali. Each can have blanks. In a text: `[force]`, and with a capital at the beginning of a sentence `[Force]`.
* `--shared shared` for every command. Without it, and with no `use` and no `[`, everything is as it was.
* `use` of something that is not there, a word that is not there: a mistake in the kind, `FILE:LINE:`. A mistake in the shared files: their name and line. A kind that says both `use g` and `fact g`: a mistake, at the second one.

`marblebox uses --kinds kinds --shared shared`: one line for each fact and word, in the order of the files: `fact g: ball, stone, well`, names of kinds in alphabetical order, or `nobody`.
