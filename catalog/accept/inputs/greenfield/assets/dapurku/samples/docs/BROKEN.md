# The phone in the fish tub

A broken log must never stop the kitchen. Lines that make no sense (half lines, rubbish, impossible dates, things we do not know) are left out and everything else works. On stderr one line: `3 baris rusak, lihat: dapurku periksa`. They stay in the file. `gabung` does not take them over. Windows line ends: fine.

`dapurku periksa rumah`, in this order:

    baris 17: 2026-12-27 beli ber
    nomor dua kali: ucok-12
    tanggal aneh: ucok-31  1970-01-02

- `baris`: the broken lines with their line number, as they are
- `nomor dua kali`: one number, two **different** lines. The phone came back from its backup and started counting again. Both lines count, both happened. By phone, then number
- `tanggal aneh`: a date before 2026. By phone, then number
- nothing to say: `beres`

`dapurku geser rumah ucok 31 sampai 44 20814 hari --hari D`: the clock was wrong. Writes `D geser ucok 31 sampai 44 20814 hari`: the lines ucok-31 to ucok-44 count as that many days later (or earlier with a minus), wherever they stand, and also when they arrive only tomorrow. The lines themselves are not changed.
