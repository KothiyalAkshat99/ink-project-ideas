# The folder and the log

`rumah/bahan.txt`, one line per thing we buy: name, the unit we count it in, how long it lasts.

    kangkung | ikat | tahan 2 hari
    beras | kg | tahan 365 hari

`rumah/catatan.txt` is the log. I write it by hand too, standing up. One line per thing that happened:

    2026-12-14 beli kangkung 3 ikat
    2026-12-15 pakai kangkung 1 1/2 ikat
    2026-12-16 buang tomat 2 buah

beli = bought, pakai = used, buang = thrown away. Lines starting with `#` and empty ones: ignore. Amounts: `2`, `1/2`, `1 1/2`, `0,5`. Comma, never a point. Keep them exact, a third stays a third.
Lines are in any order. The date counts; same date, then the order in the file.

- Bought on the 14th, tahan 2 hari: good until and including the 16th. Every purchase is its own batch.
- pakai takes from the batch that goes off first. Only from batches that are still good on that day. (Same last day: the one bought first.)
- buang too, but there the bad ones count, and they go first of course.
- More used than there was: it was all used, and the rest is `kurang`. Nothing is ever below zero. The log is right, I forgot to write a purchase.

Units: only the one from bahan.txt. A thing not in bahan.txt, another unit, a line that makes no sense: `catatan.txt line 12: ...`, exit 1.

## isi

`dapurku isi rumah --hari 2026-12-16`, what is in the house at the end of that day (later lines do not count yet). What goes off first stands first; same day, by name.

    kangkung  1 1/2 ikat  sampai 2026-12-16
    tomat  3 buah  sampai 2026-12-15  LEWAT
    beras  2 kg  sampai 2027-12-14
    kurang  2026-12-15  telur  2 butir

Two spaces between columns. LEWAT: past its day. One line per batch. The kurang lines at the end, in the order in which it happened. Nothing at all: `kosong`. Numbers as fractions: `1 1/2`, `1/3`, `4`.
(So a tomato past its day comes before the kangkung. First is first.)

## Writing from the phone

`dapurku beli|pakai|buang rumah NAME AMOUNT UNIT --hari DATE` puts the line at the end of catatan.txt and says it again: `pakai kangkung  1 ikat`.
Using or throwing more than there is (for pakai: more than is still good): not written, exit 1, `kangkung: ada 1 ikat, kurang 1/2 ikat`.

`dapurku terbuang rumah 2026-12`: what we threw away that month, by name, `tomat  2 buah`. Only what was really there. Nothing: `tidak ada`. I do not want to see this one but I want it.
