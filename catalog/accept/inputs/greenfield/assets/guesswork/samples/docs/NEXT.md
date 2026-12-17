# What to look at next

    guesswork next MODEL.gw dengue platelets ns1 tourniquet

The first name is the question, the others are what could be found out now. For each of them: how many bits the answer would be worth on average.

    H(question) = - sum of p x log2(p) over its values, with what has been observed
    worth(x) = H(question) - sum over the values v of x: P(x = v) x H(question if x = v)

    ns1 0.3120
    platelets 0.1077
    tourniquet 0.0031

Four digits after the dot (never `-0.0000`), most first, the same number in the order I typed them.

Costs, in pesos: a line `cost ns1 48000` in the model, one per thing. With `--per-cost` the list is ordered by bits per peso, and the cost stands at the end of each line. What has no cost line is free and comes first
(several free ones: by bits).
