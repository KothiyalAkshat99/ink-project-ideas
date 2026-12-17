# Phones that pass notes

No server. No internet. Often no signal. A phone = one folder. Whoever walks, drives or rides past carries everybody's messages.

    hushmesh start naseem/ naseem          make the folder, with a name (a-z, 0-9, -)
    hushmesh say naseem/ "road closed at Bostan" --at "2027-01-10 05:12"
    hushmesh read naseem/
    hushmesh carry naseem/ stick.hm        everything this phone has, into one file
    hushmesh take zarmina/ stick.hm        and out of it

`--at` is the phone's clock for this one command, minutes are enough. Without it: the real clock.

`read`, oldest first; same minute: by name, then as its author wrote them:

    2027-01-10 05:12  naseem: road closed at Bostan
    2027-01-10 05:40  zarmina: 2 trucks stuck, nobody hurt

`take` says `took 2 new`. The same file again: `took 0 new`. A message is in the phone once, however many ways it came. `carry` carries also what came from others: A to B to C must work without A ever meeting C.
Text is one line, at most 500 bytes of UTF-8 (Urdu, Pashto, Balochi, Hazaragi: as it is). Longer or empty: refused, exit 1, nothing written. `start` on a folder that is already a phone: exit 1.

These are **open** messages. Everybody who carries them can read them. For now.

## Who has seen it

`hushmesh seen naseem/`: for each of my own messages who has read it, as far as my phone knows: `2027-01-10 05:12  road closed at Bostan  seen by gul, zarmina` (by name; `seen by nobody yet`). Reading tells the others: after `read` the phone has something small to carry. Only for messages not told about before, and not for my own.

## Help

`hushmesh help naseem/ "Zarghoon, gully east of the hut, 1 broken leg"`: a message like others, but `read` shows all of them once more on top, newest first, then an empty line: `HELP  2027-01-10 06:02  naseem: Zarghoon, ...`. `hushmesh calm naseem/ "found, carried down"`: ends all help calls this phone knows of at that moment, its text is an ordinary message. A call it did not know of stays.
