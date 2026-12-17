# One base, several kitchens

`butet/dasar.txt` has one line: the way to the base folder, seen from that kitchen, `../dasar`. The base has bahan.txt, satuan.txt, resep/ and so on, but no log.

The kitchen first has everything from the base. Then its own files, line by line:

- bahan.txt: a line for a thing replaces the base's line. `hapus petai`: we do not have that here
- satuan.txt: a line for the same thing and unit replaces the base's line (and stands last in the order)
- resep/: a file of the same name replaces the whole recipe. A file with only `hapus` in it: not here
- lapak.txt, harga.txt, minggu.txt: a line for the same thing or day replaces; stalls keep the order in which they first appear, base first
- aturan.txt: added. Nobody takes a rule away

No `dasar.txt`: everything as before.

`dapurku beda butet`: what is different from the base. Things, then units, then recipes, each by name:

    bahan santan: liter, tahan 2 hari -> bungkus, tahan 90 hari
    bahan petai: papan, tahan 5 hari -> tidak ada
    satuan kangkung 1 ikat: 4 genggam -> 2 genggam
    resep gulai-ikan: lain

Recipes: `lain` (different), `baru`, `dihapus`. Nothing different: `sama`.
