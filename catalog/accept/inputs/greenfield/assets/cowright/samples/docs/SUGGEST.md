# Suggestions

Mòrag directs. She writes into our play in red, and then it is hers. She should say it, and we decide.

`cowright suggest morag/ 13 "MOIRA: Then we swim, Calum."` or `cowright suggest morag/ 13 --cut`, with `--why "he needs his name"` if she likes. The play stays as it is. A thing done: `"do":"suggest","line":...,"text":...` or `"cut":true`, `"why"`.

`cowright suggestions eilidh/`:

    1  line 13, morag: MOIRA: Then we swim, Calum.
         he needs his name
    2  line 20, morag: cut it

By the place in the play, then count, then name. None: `no suggestions`. A line that was cut meanwhile: at the end, `line cut, morag: ...`.

`cowright accept eilidh/ 1`: the line has these words now (`change` or `cut`, over all versions that stand there; if it was cut, it comes back), and the suggestion is closed: the thing has `"closes": id`. `cowright decline eilidh/ 2`: `"do":"decline","closes": id`.
Closed is closed, whoever did it. One accepts, one declines, without knowing: the words are there, the suggestion is gone. Two accept the same: the same words are one version (TOGETHER.md).

`undo` says `undone: suggestion for line 13`, `undone: decline for line 13` (cut meanwhile: the line's words). `undo` of an accept: the old words are back and the suggestion is open again. Of a decline: open again. Of a suggest: gone. A suggestion is open if nothing closes it that is not undone.

`part` and `cast` know nothing of suggestions.
