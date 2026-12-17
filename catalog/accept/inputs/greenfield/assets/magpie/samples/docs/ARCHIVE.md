# The newspaper

Twenty years of it, twenty thousand pieces, and more to come. The store is on the old disk in the cupboard, over the network cable of my neighbour, and every byte takes its time.

    magpie find --store big "Baghdasgaryan Yerevan" --stats

- prints on stderr `stats: read=48213`, the bytes `find` has read from the store
- For a question of words where at least one is rare (in at most twenty pieces), however common the others are, also when a word begins many longer ones: not more than 250,000 bytes, with ten results shown. The size of the store must not matter: with
  twice as many pieces it is not twice as much.
- read with plain `read` calls, not mapped into memory, so that I can see it from outside too (`rchar` in /proc/PID/io)
- The answers are the same as before, to the letter.

There is no second copy to ask: one `magpie` process per question, nothing that keeps running.
