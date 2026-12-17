# Sticks from strangers

Somebody put a stick on the truck that was not ours. Phone dead for an hour. Assume it happens again, on purpose.

`take` may get anything: cut, flipped, invented. It says `took 3 new, refused 5`, exit 0 (`, refused 0` is left out). Only if the file is not a stick at all: `not a stick`, exit 1. An envelope counts as refused if it

- is not formed as in WIRE.md (of version 1), is longer than 4096 bytes (key letters: 16384), or its signature is wrong,
- is a message of an epoch this phone has the key for and does not open, or its author is not in that epoch's roster, or its body is not what WIRE.md says (`t` a real time, `x` at most 600 bytes, ids of 32 hex digits),
- is a key letter that does not come from the founder of the group whose epoch it follows (if the phone has that letter, sealed or not), or that this phone has a key in and cannot open,
- is an open message and goes over the limit below.

Key letters in a stick are looked at first, then the rest in its order. Something that waited sealed and turns out wrong when its key comes is thrown away without a word.

A length in the stick that reaches past its end: the rest of the file is one refused thing, what came before counts.

The same envelope again: neither new nor refused. Somebody else's words cannot be sent again as new ones: a copy with another signature is another author, who is not in the roster.

**Floods.** Open messages anybody can write. A phone keeps at most 50 of each author it does not know (known: whoever is in one of its groups, and itself), and 1000 of unknown authors together. First come, first kept. Sealed things it cannot check (no key): at most 2000 of them and at most 2 MB together. The messages of my groups are never refused for lack of room and never thrown away for a stranger's.

It must not need more than 256 MB for any stick up to 20 MB, and no length in a file may make it take memory first and look later.
