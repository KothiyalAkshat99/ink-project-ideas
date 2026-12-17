# 1. Packets and recordings

All numbers are unsigned, high byte first.

## 1.1 The packet

| Bytes | Content |
|---|---|
| 0 | 4A hex (`J`) |
| 1 | version, 1 |
| 2 | kind: 1 = sound |
| 3 | who sends, 0 to 255 |
| 4-5 | number: one more with each packet; 0 follows 65535 (that is after 5 minutes 27) |
| 6-7 | length L of the content |
| 8 ... 7+L | content |
| 8+L, 9+L | CRC-16 of bytes 0 to 7+L: polynomial 1021 hex, start FFFF hex, not reflected, no final XOR (`123456789` gives 29B1 hex) |
| 10+L ... | for later programs. A program that does not know it skips it |

Sound: one block = 120 samples at 24000 per second = 5 ms, one channel, one byte per sample, mu-law as in ITU-T G.711 (FF hex = 0, 00 hex = -32124, 80 hex = +32124). L = 120.

## 1.2 The recording

What came in, as it came in. File `*.rec`: the 8 characters `JAMREC1` and a newline, then for each packet: 8 bytes arrival in microseconds (of our clock), 2 bytes length, the packet as it was. In order of arrival.

## 1.3 jam play

    jam play evening.rec evening.wav
    400 blocks, 2.000 s: 3 missing, 2 twice, 14 out of order

- The number on 16 bits is continued: each packet is at the place closest to the highest place so far (a difference of -32768 to 32767). The first one that arrived is the beginning of this counting.
- The wav (16 bits, one channel, 24000): from the lowest place to the highest, each block at its place. A place without a packet: 120 times 0. It is `missing`.
- The same place again: the first one counts; `twice`.
- Arrived with a place lower than the highest so far, and not twice: `out of order`.
- The blocks in the line: places from lowest to highest. Seconds with three digits.
- Always `blocks`, `packets`, also for 1.
- WAV header: the ordinary 44 bytes. A recording without packets: `0 blocks, 0.000 s: 0 missing, 0 twice, 0 out of order` and an empty wav.
- A packet that is not as in 1.1: skipped (chapter 7 will say more).

## 1.4 jam send

    jam send violon.wav out.rec --who 3 --number 65500

The other direction: block k of the wav in a packet with number 65500 + k, arrival 5000 x k. The last block is filled with 0. Without `--who`: 1, without `--number`: 0. mu-law: for each sample the code of G.711: s = min(|x|, 32635) + 132, the exponent is the position of the highest bit of s minus 7, four bits below it the mantissa, all bits inverted, sign bit 80 hex for negative (before inverting). Other wav files (stereo, other rates, 8 bits): exit 1, one sentence, no output file. Says `400 packets`.

## 1.5 Several musicians

A recording can have packets of several people. `jam who evening.rec`: `3: 400 packets, 2.000 s` per line, by number (packets that arrived, and the length as above). `play` with several: `--who 3` is needed, otherwise exit 1.
