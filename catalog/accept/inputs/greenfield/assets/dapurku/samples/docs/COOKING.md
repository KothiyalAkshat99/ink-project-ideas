# Recipes

`rumah/resep/tumis-kangkung.txt`:

    untuk 5
    kangkung 2 ikat
    bawang-merah 5 siung

First line: for how many people. Then one thing per line.

## bisa

`dapurku bisa rumah --hari D`: what I can cook that day with what is still good (the whole recipe, for as many people as it says).

    tumis-kangkung  kangkung sampai 2026-12-16
    telur-balado  cabai sampai 2026-12-19

Behind the dish: the thing in it that goes off first and its day (same day: by name). Dishes sorted by that day, then by name. None: `tidak ada`.
A recipe with a unit the program cannot turn into ours stands at the end: `satuan?  sambal-terasi  terasi: sdt bukan bungkus`. That is not "cannot cook", that is "cannot count".

## masak

`dapurku masak rumah tumis-kangkung --hari D [--untuk 8]`: cooked. One pakai line in the log for each thing, in the order of the recipe, scaled exactly to the number of people. Prints `kangkung  3 1/5 ikat` and so on.
Not enough of something: nothing is written, exit 1, `kurang kangkung 1 ikat, telur 2 butir`.

## hampir

`dapurku hampir rumah --hari D`: dishes for which exactly **one** thing is missing or too little: `soto-ayam  tinggal ayam 1/2 ekor`. By name of the dish. (tinggal = only that.)

## nilai

`dapurku nilai rumah tumis-kangkung 4 oleh dimas --hari D`: 1 to 5, everybody may, writes `2026-12-16 nilai tumis-kangkung 4 oleh dimas`. The newest one per person counts. `bisa` shows the average behind the dish, one decimal, halves up: `  nilai 3,5`.
