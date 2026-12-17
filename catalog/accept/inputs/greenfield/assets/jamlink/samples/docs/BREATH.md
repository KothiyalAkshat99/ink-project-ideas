# 8. The breath

Odile breathes in before she begins. Half of us begin with that breath, and the gate has cut it off, since November. We thought it was the line.

- `send --gate` is gone: exit 1, one sentence. Every block goes out as it is.
- Recordings with `quiet` packets are from evenings that happened. They can be played as before.

## 8.1 jam breaths

    jam breaths RECORDING
    0:01.250  0.415 s
    0:07.005  1.200 s
    2 places, 1.615 s in all

Where the gate has cut: runs of `quiet` packets (one after the other by place, missing ones between them belong to it) of at least 200 ms which are followed by sound: that is where somebody has breathed. Beginning as minutes:seconds in the recording as `play` makes it, and length from the first to the last quiet one. None: `nothing was cut here`.

## 8.2 jam level

`jam level FILE.wav`: per second the largest absolute value and a bar: `   0 s   1204 #########`: one `#` per 2 dB above -72 dB: n = the largest whole number with 10^((n x 2 - 72) / 20) x 32768 <= value, at least 0. `%4d s %6d `. So that Odile can see her breath.
