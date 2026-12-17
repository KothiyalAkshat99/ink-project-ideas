# No more hints

- The key `hint` is gone, in the terminal too. In a file of keys: `game.txt:14: hint is gone (tilewright convert PUZZLE game.txt)`, exit code 2, before the first screen, and no dump.
- New word: `lay F 1,2 1,3 2,1`: puts away what is held and lays this tile on these cells, if there is one left, it fits its form and they are empty; otherwise nothing.
- `tilewright convert twelve.tile game.txt`: writes `lay ...` in the file for each `hint`, with the tile that it has laid, or `drop`, if it had laid none. All other lines stay. The screens are the same as before. Prints `3 hints`.
- "can be finished" stays. One may know that one is wrong.
