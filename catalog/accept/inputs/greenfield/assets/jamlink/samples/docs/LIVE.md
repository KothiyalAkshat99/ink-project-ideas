# 3. Live

`play` knows the end. On the evening nobody does.

    jam live evening.rec evening.wav --log evening.log

The clock ticks every 5000 us, the first tick is the arrival of the first packet. At each tick one block leaves for the loudspeaker. It can only be one that has arrived before this tick or at it. The last tick is the one at which the last packet that arrived is played or given up.

`evening.log`: one line per tick: `TICK PLACE` or `TICK -` if nothing was played (silence, 120 times 0). TICK from 0. PLACE as in 1.3, the first packet that arrived is 0 (so there can be -1). The wav: one block per tick.

I do not say how. I say what I measure:

1. Places only go up. None twice.
2. Delay of a block = its tick's time - (its place x 5000 + the smallest value of arrival - 5000 x place in the whole recording). Never more than 80 ms, for none.
3. Blocks that arrived and were not played, and ticks without a block while later ones are still to come (apart from packets that never came): together at most 10 of 100 packets.
4. The mean of all delays: at most 25 ms above `B`. B: cut the recording into pieces of 10 s of arrival; for each piece the smallest delay at which 99 of 100 of its packets would be in time; the mean of these.

So: when the line is good it must be near, when it gets bad it must move away, and come back.

## 3.1 Work

`--stats`: last line on stderr: `most looks: 41`. A look: one value of one packet (or one cell of a table about packets) is read. Counted from one tick to the next, all that happens there including packets that arrive, divided by (packets that arrived in it + 1), rounded up. The largest of all ticks: at most 400. Whether the evening has lasted a minute or three hours must not matter.
