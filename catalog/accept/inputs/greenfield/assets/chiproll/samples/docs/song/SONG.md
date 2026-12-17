# A song

(Haruto. Written on the ferry, so it is short!)

A song is a text file, `name.roll`, UTF-8. `./chiproll log morning.roll` prints what the sound chip has to be told, frame by frame. Sada-senpai's MSX reads such logs from a card and plays them.

    chiproll 1
    title 灰の朝
    tempo 150
    order A A B A

    ; the part everybody remembers
    pattern A
    C-4 F | E-3   | ...
          |       | G-4 8
    E-4   | ===   |
    ...   | C-3 A | ===

- First line: `chiproll 1`. Then `title`, `tempo`, `order` (the patterns one after the other), in any order. Empty lines mean nothing, except that one ends a pattern. A line that begins with `;` is a remark; not inside a pattern.
- A pattern has a name (letters and digits) and 1 to 64 rows. A row has three cells, for the voices A, B, C, with `|` between them; missing ones are empty. `...` and nothing are the same: what sounds goes on.
- `C-4`, `C#4`, ... `B-8`: a note begins. A-4 is 440 Hz, the lowest is `C-1`. Only `#`, no flats. `===`: the voice is silent from here.
- A single hex digit behind it (or alone) is the volume, 0 to F. Without one the last volume of that voice goes on, also into the next pattern. At the start it is F. After `===` a volume alone is remembered but nothing sounds.
- Tempo: beats in a minute, four rows are a beat. The machine has 60 frames in a second, so a row has 900 / tempo frames. That must be a whole number, so 150 is fine (6) and 140 is not. For now!
- Mistakes: exit 2, on stderr `FILE:LINE: why`, every wrong line. A pattern in `order` that does not exist is a mistake in the line `order`.
