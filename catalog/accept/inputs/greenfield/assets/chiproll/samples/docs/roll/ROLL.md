# The paper roll

At the Ohara festival in November the circle gets a wall in the arcade, eight metres long. I want the song on it as a roll of paper, like for a mechanical piano, so that people can walk along the music.

`./chiproll roll song.roll -o roll.png`: a PNG, 8 bits for a colour, RGB.

- Each row of the song is 8 pixels wide, from the left, in the order it is played. Each semitone is 8 pixels high, high notes above. From two semitones above the highest note of the song to two below the lowest. So the picture has rows * 8 by (highest - lowest + 5) * 8 pixels.
- A note is there from its row until `===`, the next note of that voice, or the end, whatever volume or effects do. `to:` is a note here.
- Colours: A is E0452B (the lava), B is 2B6FE0 (the bay), C is F0B400 (the trams). In the inner 4 by 4 pixels of each 8 by 8 field where a voice sounds there must be exactly its colour. If two have the same note in a row: the first of A, B, C.
- Where nobody sounds, nothing in the inner 4 by 4 may have one of these three colours. Everything else is yours: paper, bar lines, the border, how a note begins. It should look good from five metres!
