# somebody to race against at 3 am

`driftcart bot TRACK --level easy|medium|hard --ghost-out FILE`: a driver that finds its own way. it has a track file and the same six keys as everybody, nothing else. no extra speed, no rails, no list of tracks it knows. it writes a ghost like any other and prints `hard: 0:31.81 (1909)`.

- all three finish on every track that can be finished.
- hard is faster than medium, medium faster than easy, always. easy should be beatable by my mother.
- hard has to be good. times i think a program can do: treino 12 seconds, vale 46, feitoria 41, rodoviaria 36. easy is not slower than three times hard.

in a race: `race TRACK --keys mine.keys --bots hard,medium,easy`: they drive as karts after the ones with keys, in this order, names `hard`, `medium`, `easy`, and they see the others and the boxes. same seed, same race.
