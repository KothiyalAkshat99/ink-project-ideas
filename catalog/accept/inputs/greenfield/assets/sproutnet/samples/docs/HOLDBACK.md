# --hold-back

`train --hold-back 20`: before it starts, 20 percent of the training rows are put aside and never trained on. From every
label the same share: rows of that label x 20 / 100, rounded down. Which ones comes from the seed.

After every epoch it also says how many of those it gets right, and at the end it keeps the epoch that did best on them
(the first of equals). The recipe gets

    hold-back 20 54 rows        the percent, and how many rows were put aside altogether
    kept 17
