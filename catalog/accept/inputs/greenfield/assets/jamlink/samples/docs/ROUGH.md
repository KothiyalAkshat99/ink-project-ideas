# 7. Rough weather

What is in a recording came from the internet, so it is anything.

## 7.1 What is thrown away

In this order, each packet once, for the first reason:

1. `short`: fewer than 10 bytes, or fewer than 10 + L
2. `foreign`: byte 0 is not 4A hex
3. `version`: byte 1 is not 1
4. `checksum`
5. `kind`: not 1 or 2, or an L that does not belong to it
6. `far`: the place is more than 2000 (10 s) away from the highest place so far. Except 7.3

They count nowhere else. `play`, `live` and `mix` then have a second line (`mix`: per person, behind the name's line; only those whose `who` can be read: 4 to 6; 1 to 3 belong to nobody and come at the end): `thrown away 14: 3 short, 9 foreign, 2 far` (only what is there, in this order; nothing at all: no line).
A recording that ends in the middle of a packet: up to there. A file that is no recording: exit 1.

However far a number jumps: memory at most 128 MB, no file of hours with zeros.

## 7.2 A hole

A hole of 120 times 0 is a click. A missing block is now: the last block before it that was there, x 1/2; the next one missing x 1/4, then 1/8, from the fourth on silence. Each sample divided, cut toward 0. The block after `quiet` is quiet. In `play`, `live` (a tick without a block) and `mix` (missing or late). Before the first block: silence.

## 7.3 A new start

Rémi's computer restarts, his numbers begin again anywhere. If 20 `far` packets come one after the other (others of other people or thrown away for other reasons between them do not matter), each with the number of the one before plus 1 to 5, then it is a new start: the **first of these 20** gets the place behind the highest so far, all of them count and are not `far`, and the counting goes on from there. Lateness, delay and the b of `mix` are measured anew from there, only with the packets of this part. `play` says `, 1 new start` at the end of its first line (`2 new starts`).
