# Only us

The shepherd carries the stick. The shepherd is fine, but the shepherd's cousin talks.

    hushmesh card naseem/                          prints my card
    hushmesh found naseem/ rescue zarmina.card gul.card --at T      a group: I and these
    hushmesh say naseem/ --to rescue "fuel is at Gul's" --at T
    hushmesh read naseem/ --to rescue

`found`: makes the first key letter (WIRE.md). The others are in as soon as a stick with that letter reaches them. `say` to a group this phone is not in: `naseem is not in rescue`, exit 1. One phone can be in several groups; names of groups are unique on a phone, the first one wins.

`read` without `--to` shows the open ones only, as before. With it only that group, in the same form. `help` and `calm` take `--to` too (a calm ends only calls of its own conversation). `seen` is only for the open ones. In the first line of a group's `read` stands who is in it: `rescue: gul, naseem, zarmina`, then an empty line.

Everybody carries everything, also what they cannot read. `hushmesh held shepherd/`: `open 2, readable 0, sealed 7` (sealed: group messages and key letters this phone has no key for; readable: the group messages and key letters it has).

A message counts only if its signature is right and the author is in the roster of its epoch. A message that comes before its key letter waits sealed, and is checked when the letter is there. The name shown is the one in the roster, not the one the message claims.

## Is that really Zarmina?

`hushmesh words naseem/ rescue`: one line per member: name, then five groups of five digits, from SHA-256 of sign key and box key (both as bytes, one after the other): the first 20 bytes, four by four, each as a number modulo 100000, always five digits: `zarmina  04711 22031 60213 00017 51155`. We read them to each other on the phone, when there is one.
