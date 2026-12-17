# Two people after all

`kinweave apart FAMILY A B "WHY"`: A and B were joined and should never have been. It writes the same `differ` line as before. What has to come out is the family as it would be
**if I had known from the start**: my decisions are taken again in their order, with the `differ` ones first, and a join that would bring A and B together is set aside. Everything
else I did in the meantime stays, each with the mention I typed at the time: later joins, notes, names.

It prints

    mireille-31 differ FL-1889-052/1 PL-1866-031/1
    set aside: mireille-4 same PL-1866-031/1 FL-1889-052/1
    Veerapen Ramsamy (FL-1889-052/1): FL-1889-052/1 FL-1890-003/1
    Veerapen Ramsamy (PL-1866-031/1): PL-1866-031/1 PL-1891-214/1

First the new line, then what is newly set aside, then A and B with all their mentions now.
They are refused if they are two people already. `differ` for two joined mentions is refused as before.

`quarrels` goes on showing what is set aside.

# Look again

After those lines `apart` also gives me a list to check: my own decisions (`same`, `differ`, `note`, `call`) that are newer than the oldest join it set aside and have a mention of one of the two in them. Not
a fault, only: I took them for one person when I wrote that. One line each, oldest first:

    look again: mireille-17 note FL-1889-052/1
    look again: mireille-19 same BOX-03/1 PL-1866-031/1

# Taking back

`kinweave undo FAMILY` takes back my newest decision that still counts, whatever it was, by adding `mireille-32 | undo | mireille-31`. It prints
`taken back: mireille-31 differ FL-1889-052/1`. Again takes back the one before. In `decisions` such a line ends in `  (taken back)`. Nothing left: `nothing to take back`, exit 1.
