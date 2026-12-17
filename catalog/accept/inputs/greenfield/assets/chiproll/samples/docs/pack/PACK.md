# Small enough for the game

Kota writes the circle's game for a 32 KB cartridge. For all music together there are 10 KB. He has written the player, it is fixed, and reads this:

    byte 0: frames in a second (50 or 60). Then commands:
    00..3F          the next 1 to 64 frames begin (so first registers, then this)
    4r vv           register r (0 to A) becomes vv
    5r              register r one up          6r      one down
    80..FF hh ll    plays 3 to 130 bytes of this file (80 is 3) from byte hhll on, then goes on behind these three bytes
    7F              the end

- A frame is complete when a 00..3F comes. The song has exactly as many frames as its log.
- A played piece must consist of whole commands, and may lie anywhere in the file, before or behind. There may be 80..FF in it again, four deep at most, and no 7F.
- All registers are 0 at the beginning.
- `./chiproll pack song.roll --rate 60 -o song.bin`. It prints `log 5120 bytes, packed 812`: what 4r vv and waiting alone would need, and what the file has. With `--limit 900`: if it does not fit, exit 3 and no file.
- **What the player plays is the log of the song, every register in every frame.** Nothing is simplified.

What I need at 60 frames, with my last drafts by hand I was at about twice that:

| | log | at most |
|---|---|---|
| ferry.roll | 10557 | 2425 |
| shirokuma.roll | 9184 | 1475 |
| tram.roll | 6721 | 1975 |
| night.roll | 17023 | 3650 |
