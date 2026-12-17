# Units. Nobody cooks in kilograms

Always true: 1 kg = 1000 g, 1 ons = 100 g, 1 liter = 1000 ml, 1 gelas = 250 ml, 1 sdm = 15 ml, 1 sdt = 5 ml. (An ons is 100 g. Not the English one!)

The rest depends on the thing. `rumah/satuan.txt`:

    bawang-merah: 1 siung = 8 g
    bawang-merah: 1 genggam = 5 siung
    kangkung: 1 ikat = 4 genggam
    gula: 1 sdm = 12 g

One line can lean on another, in any order, and both ways: the gula line also says how many spoons are in a kilo, and because spoons, glasses and litres hang together, a sdt of gula is 4 g.
Two units with no way from one to the other: `bawang-merah: ikat bukan kg`, also if the lines go round in a circle. That is an error then, not a program that hangs.

Now every line in the log and in the recipes may use any unit that can be turned into ours. Everything **exact**. Three times a third of a bunch is a bunch and then the bunch is gone, not 0,0001 left.

## How an amount is written

In our unit (bahan.txt) if the fraction there has 4 or less below the line. Otherwise in the first unit in which it does: first those of satuan.txt for this thing in the order of the file, then g, then ml. If none does: our unit with the fraction as it is, `2 5/7 kg`.

## ukur

`dapurku ukur rumah 3 genggam bawang-merah siung` says `3 genggam bawang-merah = 15 siung`. The fraction as it is.
