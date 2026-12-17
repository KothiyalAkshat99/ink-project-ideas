# time trial

`driftcart trial TRACK --keys FILE` prints a line for every gate and finish line, and then the time:

    lap 1 gate 1 0:03.63
    lap 1 gate 2 0:05.46
    lap 1 gate = 0:08.25
    finished in 0:08.25 (495)

the number in brackets is ticks. or `not finished`.

`--ghost-out FILE --name Thiago` keeps the run, if it finished (otherwise `not finished, no ghost` on stderr, exit 1):

    ghost
    track Treino
    name Thiago
    ticks 495
    keys
    120 G
    ...

`--against GHOST` drives against one: behind each line how far behind, `+0.25`, or ahead, `-0.10` (the difference in ticks, / 60, cut off), as long as the ghost has been there. no ghost of another track.

`driftcart ghost TRACK GHOST` drives a ghost again and says `Thiago: 0:08.25 (495), as it says`, or `Thiago: says 400, but it is 495`, or `Thiago: says 400, but it does not finish`, exit 1 for the last two. so nobody sends me an edited one.
