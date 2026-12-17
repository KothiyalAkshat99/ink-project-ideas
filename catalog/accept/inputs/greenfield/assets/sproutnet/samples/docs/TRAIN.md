# train

    sproutnet train NET --data FILE.csv --out MODEL [options]

| option | if I leave it out | what it is |
|---|---|---|
| `--epochs N` | 20 | times through the whole data file |
| `--seed S` | | a whole number; first weights and the order of the rows come from it, nothing else is random |
| `--lr X` | 0.05 | how far one step goes |
| `--batch N` | 16 | rows per step; the last step of an epoch takes what is left |
| `--momentum X` | 0.9 | |
| `--decay X` | 1 | after every epoch lr is multiplied by this |

A data file is CSV with a header. First column the label (any text), then the numbers, whole, 0 to 255. My files are in
the order I recorded them, all of one kind and then all of the next.

A net file (`nets/*.net`) has one layer per line, `#` starts a comment:

    input 32            how many numbers come in
    dense 24 relu       every output sees every input; relu cuts below zero
    dense 5             the last one: as many outputs as there are labels

After each epoch one line: `epoch 3 loss 0.4127` (the mean over the rows of minus the log of the probability it gave the
right label, natural log).

Same net, data, options and seed: same model file, byte for byte.
