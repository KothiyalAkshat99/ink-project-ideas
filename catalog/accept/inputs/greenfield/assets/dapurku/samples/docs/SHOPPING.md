# The list for the pasar

`dapurku belanja rumah --masak soto-ayam,tumis-kangkung:8 --hari D`: what I have to buy to cook all of these (a number behind the colon: for so many people), all together, minus what is in the house and still good on that day. `bawang-merah  2 ons`, by name. Nothing to buy: `tidak ada`.

## Stalls

`rumah/lapak.txt`: where we buy it and the smallest amount they sell.

    kangkung | sayur | 1 ikat
    ayam | ayam | 1/2 ekor
    udang | ikan | 1 ons

With this file the list is rounded up to whole multiples of that amount and grouped by stall, stalls in the order in which they first appear in the file, by name inside. Things without a stall: last, under LAIN, not rounded.

    SAYUR
      [ ] kangkung  2 ikat
      [ ] tomat  5 buah
    IKAN
      [ ] udang  3 ons

## SMS

`--sms`: no signal for anything else behind the fish hall. The same things in the same order, `kangkung 2 ikat, tomat 5 buah`, cut into messages: as many things as fit in 150 characters go into one, a thing is never cut. Then `1/2 ` and `2/2 ` in front (these do not count for the 150). One message: `1/1 `.
