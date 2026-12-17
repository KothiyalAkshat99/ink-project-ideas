# Starting from another model

`train NET --start-from MODEL`: layers that have the same shape in both begin with MODEL's weights, the rest begin fresh.
The last layer always begins fresh. `--freeze N`: the first N layers (a pool counts as a layer) are never changed. A layer
that is to be frozen and does not have the same shape in MODEL: refuse, and name it.

The recipe gets, at the end,

    start-from old/wand-home.snn crc 91ab33f0        CRC-32 of that model file
    freeze 2                                         only if I said so

# Two models on one file

    sproutnet differ MODEL-A MODEL-B --data FILE.csv

    row 7 ය: A ය, B ර
    row 31 හ: A ස, B හ
    A right 88, B right 97, of 105

One line for each row (counted from 1) on which they do not say the same: the true label, then what each says.
