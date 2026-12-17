# The recipe in a model

`recipe N` in the model file is followed by N lines, `key value`, in this order:

    net nets/birds.net
    data calls/train.csv 550 rows crc 3f1c09aa      rows without the header; crc = CRC-32 of the file, 8 hex digits
    epochs 30
    lr 0.05                                          as I typed it, or the default
    batch 16
    momentum 0.9
    decay 1
    seed 7

Every option is there, also the ones I did not give. If I gave no `--seed` the program picks one itself and writes it
here like any other.

`sproutnet info MODEL` prints

    labels: demalichcha koha kottoruwa polkichcha trishaw
    weights: 917                                     all of them, the b numbers too
    net: nets/birds.net
    data: calls/train.csv 550 rows crc 3f1c09aa
    ...

and so on, the recipe lines with a colon after the key.

Later keys go at the end. The first two I know of:

    watch wand/test.csv 150 rows crc 88d0c1e2        --watch FILE: also say after every epoch how many of FILE are right
    kept 17                                          --keep-best: the epoch whose weights were kept, the one with the
                                                     most right on the watched file (the first of equals)
