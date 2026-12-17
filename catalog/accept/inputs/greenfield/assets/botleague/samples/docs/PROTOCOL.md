# How a bot talks to the league

A bot is a folder with a `bot.txt`:

    name mansaf
    author Lina Haddad
    run python3 bot.py

`run` is started inside that folder, without a shell; the words are split at spaces. It talks over stdin and stdout, one line at a time, small letters, words with one
space between.

| league says | bot answers |
|---|---|
| `game siga first 4711` (the game; `first` or `second`; its seed) | `ready` |
| `go` (only to the first player, once, when both are ready) | its turn: `put a1 b2`, `move a1 a2` or `pass` |
| `put d4 d5`, `move b2 b3`, `pass`: what the other one did | its turn |
| `end win 7 1` (`win`, `loss` or `draw`, its own stones, the other's) | nothing, it should stop |

A line that starts with `#` is the bot thinking aloud, not an answer. Skip it.

After its last answer a bot does not get the other's turn if there is none. A bot that does not need luck can ignore the seed. A bot that does should
take all its luck from there, so that a game can be played again.
