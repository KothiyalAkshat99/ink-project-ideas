# With money

`lari: 2.50` in `estate.txt`: what one point is worth to this family. I ask them before anybody has written wishes.

`fairshare level FOLDER`: for the split in `split.txt`. Everybody should have the same number of points in their own eyes, the average. Who has more pays the difference times `lari`, who has less receives it.

    Nino has 412, gets 170.00 lari
    Giorgi has 530, pays 125.00 lari
    Luka has 498, pays 45.00 lari

    Giorgi pays Nino 125.00
    Luka pays Nino 45.00

Average as an exact fraction. Everything in tetri (1/100 lari), cut towards zero. If the payers' sum and the receivers' sum are then not the same, on the side that has less those who lost most by cutting get one tetri more each, as many as needed (the same loss: first in `people`). Who has exactly the average: `Nino has 480, nothing to pay`.

The payments: the one who pays most of what is still open pays the one who gets most of what is still open, as much as possible; the same amount: first in `people`. Again, until nothing is open. `nobody pays anything` if it is so.
`paid.txt`, written by the family: `2026-03-02 Giorgi Nino 125.00`. With this file a third part: `still open: Luka pays Nino 45.00`, one line each, worked out from what is open after the payments in the same way, or `all paid`. If somebody paid too much they get it back the same way.
