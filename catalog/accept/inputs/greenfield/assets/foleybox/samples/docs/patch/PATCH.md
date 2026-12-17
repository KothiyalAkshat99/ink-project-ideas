# A patch

One sound is one text file, NAME.foley. `#` starts a comment, empty lines do not matter, words are divided by blanks.

    patch beep            # a name, for people; the program uses the file's name
    layer
      wave sine           # sine, triangle, saw, square
      freq 880            # Hz, 20 to 15000
      attack 5            # ms, from nothing to full, 0 to 5000
      hold 40             # ms at full, 0 to 5000
      release 200         # ms, from full to nothing, 1 to 5000
      start 0             # ms of silence before it, 0 to 5000
      gain 60             # percent, 0 to 100

One to four layers, they sound together. Left out: sine, 440, attack 2, hold 0, release 100, start 0, gain 100. All numbers are whole numbers.

`foley render FILE.foley --out FILE.wav [--seed N]`

- WAV as our console takes it: PCM, one channel, 16 bits, 32000 samples a second, nothing but the `fmt ` and `data` chunks.
- A layer is start + attack + hold + release long, 32 samples a ms, and the file exactly as long as its longest layer.
- At gain 100 a layer reaches full scale while it holds (32767, a few percent less is fine). Gain 50 is half of that. Layers are added; what goes over the top is cut at the top.
- A wave begins at its zero crossing (sine, triangle). How the release falls is for your ears, but it only falls, and it arrives at nothing. No clicks: not at the beginning, not at the end, not between attack, hold and release.
- `--seed` does nothing yet.
