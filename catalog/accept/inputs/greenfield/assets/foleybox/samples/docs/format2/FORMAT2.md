# Patches, format 2

The first line that is not empty or a comment says `format 2`. A file without it is format 1, for ever, and so is `format 1`.
Different in format 2:

    gain -9               # dB, 0 to -60. `gain 35%` still works and means what it meant
    curve 2               # how the release falls: 1 a straight line, 2 steeper, 3 steepest
    slope 2               # low and high: 1 as before, 2 twice as steep (12 dB an octave)

Left out: gain 0, curve 3, slope 2 (format 1 knows neither). `curve old` and `slope old` mean: as format 1 does it.
`vary gain N` next to a gain in dB: up to N dB more or less, never above 0. Next to a gain in percent: as it was.

**Old sounds do not change.** 300 patches are in the shipped game, players know them. Every format 1 patch, every old bank (FBK1) and every script with them: the same samples as before, for every seed.

`foley upgrade OLD.foley --out NEW.foley` writes the patch in format 2, and it sounds sample for sample the same, for every seed. An echo line is left out. A format 2 patch stays what it is.

Banks: one with only format 1 patches is byte for byte the bank of BANK.md. As soon as one is format 2 the file begins with `FBK2`; how it goes on is up to you, write it down next to BANK.md. Old and new patches may stand together in a bank and in a script.
