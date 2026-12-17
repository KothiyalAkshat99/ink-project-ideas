# 5. Two clocks

Her sound card says 24000 and means 24002. Ours says 24000 and means 23999. That is 125 parts in a million. After three hours it is 1.35 s.

`*.times`: a text file, one line per packet, only every 20th packet: `ARRIVAL NUMBER`: microseconds of our clock, number as in the packet (16 bits).

    jam clock longue.times > rates.txt

Per second of our clock, from the first arrival on, one line: `SECOND RATE`: 0, 1, 2, ... and the rate at which we play in this second, in millionths faster (+) or slower (-) than 24000 by our clock, with three digits: `17 +83.412`. `0 +0.000`. Up to and with the second of the last packet.

- The rate for a second can only come from packets that arrived **before** this second begins.
- D = blocks that her card has made until now, minus what we have played. From minute 10 to the end, at each second: D differs from its value at minute 10 by not more than 2 ms.
- Nobody must hear it: from one second to the next the rate changes by not more than 20 millionths, never above 500 or below -500.
- The packets wander by up to 40 ms. The shortest way stays the same. Her card gets warm: a few millionths within an hour.

## 5.1 jam bend

    jam bend in.wav out.wav +83.412

Plays a wav that much faster: sample k of the output is the input at k x (1 + rate / 1000000), a straight line between the two neighbours, rounded to the nearest whole number (half: up). The last one is the last position that is not behind the last sample. Rate with at most three digits behind the point, between -500 and 500 (otherwise exit 1). Also after three hours the position is exact: it is a fraction, not a sum of rounded steps.
