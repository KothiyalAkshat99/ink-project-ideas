# What never happens in my kitchen

`rumah/aturan.txt`, one rule per line:

    terasi berisi udang
    sambal-jadi berisi terasi
    alergi dimas udang
    puasa 2027-02-08 sampai 2027-03-09
    tamu 2027-02-13 pak-wayan tidak sapi
    tamu 2027-02-14 ci-lien tidak ayam sapi ikan udang telur

- `X berisi Y`: there is Y in X. And what is in Y is in X too. Dimas does not care how many corners.
- `alergi WHO THING`: a dish with that in it, or with something that contains it, is not cooked. Not on any day. He eats what is on the table when I am not looking.
- `tamu DATE WHO tidak THINGS`: on that date no dish with any of these. Several guests on one day: all of them.
- `puasa FIRST sampai LAST`: on these days two meals, `sahur` (before dawn) and `buka` (evening), both from different dishes. For sahur only recipes with `untuk 5 cepat` in the first line. Outside of it one dinner, as before.

`minggu` then prints `senin 2027-02-08 sahur  telur-dadar` and `senin 2027-02-08 buka  soto-ayam`. Still no dish twice in the seven days. Fixed days (minggu.txt) are for the evening; on `libur` there is still a sahur.

**A rule is never broken to waste less.** Not a little. With rules the plan need not be the best one, but the terbuang line must be true.

If there is no such week: exit 1, first line `tidak bisa`, then for every meal for which no dish is allowed at all `2027-02-14 buka: tidak ada masakan yang boleh`. Only if there really is none. If I find one by hand after it said tidak bisa, I delete it.
