# The full list for the keyboard

`sozdik build --roots R --rules F --out LIST --cache DIR` writes every form of every root, one per line, each once, in
alphabetical order (docs/ENDINGS.md), UTF-8, a line end after the last one too.

DIR belongs to sozdik; it may keep there what it likes, and an empty or missing DIR only means more work.
With the same roots and rules LIST is the same, byte for byte, whatever DIR holds.

`--stats` prints on the error stream

    stats: made=1230 kept=218346

`made` counts the forms (one root with one way through the slots) that were put together in this run, `kept` those taken
over from DIR. Together they are all of them.
