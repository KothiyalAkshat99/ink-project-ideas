# a frame is 16 milliseconds

one evening Rafa's wifi was gone for a second and a half. then everything came at once and my laptop played 90 ticks in one frame, and everybody's game stood still.

- **in one frame one player's machine plays at most 24 ticks**, the new one included. if there is more to repair it goes on in the next frame, and the next, until it is there. what one sees meanwhile is not exactly right, that is fine; what stays in the end has to be.
- and not more work than needed. if the guess was right, nothing is played again. if it was wrong in tick 40, then from tick 40 and not from the last tick that everybody was sure of.

`net --stats` prints on the last line of stderr `stats: ticks=12345 most=24`: all ticks played by all players in all frames 1 to N, and the most that one player played in one frame. what comes after the last frame does not count.

for links/three-flats.link with the keys in keys/flat-*.keys (1800 frames, three players) i want fewer than 40000 ticks. for links/wifi-gone.link also.

## ten minutes

36000 frames and four players: less than 48 MB of memory. nobody needs a state from a minute ago.

## lead

what the fighting games do: my own keys come a little late for me too, then there is less to guess. `net --lead 3`: what is pressed in frame f counts in tick f + 3, in the first three ticks nobody presses anything, and a packet that says 47 has all keys up to tick 50. the same for everybody, so in the end it is the race of keys that start three ticks later.
