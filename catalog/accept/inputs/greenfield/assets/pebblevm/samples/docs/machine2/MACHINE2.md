# Pebble 2

Everything as in the Pebble (docs/machine, docs/clock), except:

- The screen is 96 x 64 and lies at 0xD000-0xE7FF. `sp` starts at 0xD000, programs end below it. `--screen` gives 64 lines of 96.
- 16000 cycles in a frame. `mul` and `muli` cost 2, `div`, `divi`, `mod`, `modi` 6.
- Two new instructions: `45 jls a, b, n` jumps if a < b with sign (cost like jlt). `61 copy a, b, n` copies n bytes from address b to address a, as if all were read first; 4 cycles + one for every 8 bytes begun.
- Dividing by 0 gives 65535, modulo 0 gives a. No fault.

A source is for Pebble 2 if it has the line `.console 2`; `.console 1` or nothing is the old one. Its cartridge has 2 in the byte for the version.

**Old cartridges run as they always did.** Sixty of them went around on memory sticks, I cannot call them back. A cartridge with version 1, and a source without `.console 2`, does after the same tape exactly what it did: every byte, every cycle, every late frame, every fault. Also where it did something that was never meant.
(`jls` and `copy` in a source for the old console are unknown instructions.) A version other than 1 or 2: exit 2.
Pip stays on the old one.
