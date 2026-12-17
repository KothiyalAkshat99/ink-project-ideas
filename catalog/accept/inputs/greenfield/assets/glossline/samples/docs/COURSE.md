# A course out of our own sentences

`course --known LIST` puts sentences in an order in which a child can learn them: `LIST` is a file with one word per line that the child knows already. Each sentence may bring at most one entry the child has not met, in this file or in an earlier sentence of the course. Pieces that are in no entry (`?`) make a sentence useless.

* No sentence twice. Go on as long as there is any sentence left that fits: a course must not stop early.
* Among those that fit, one that brings nothing new waits until after one that does, unless there is none. Apart from that the order is yours.

One line each: the name, the new word or `-`, the sentence, separated by tabs.

    yams.002	uma	E uma nuvi.
    tavi.001	-	Nuvi e sua.
