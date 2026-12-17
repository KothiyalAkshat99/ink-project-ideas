# 9. Twice

One packet in thirty does not arrive. So each packet carries the block before it once more, behind the checksum, where the old program does not look (1.1).

## 9.1 Behind the checksum

Pieces, one after the other: 1 byte kind, 2 bytes length, content. Then 2 bytes CRC-16 over all the pieces (only them). Kinds: `01` = the block before (120 bytes mu-law). Others: skip. If that CRC is wrong or the lengths do not fit, the packet counts as if there were nothing behind the checksum.

A place without a packet of its own, whose block is in the next one: that block is played. `play` counts it as `3 saved` behind `missing`, and then not as missing: `400 blocks, 2.000 s: 1 missing, 3 saved, 2 twice, 14 out of order` (the word is only there if it is not 0). `live`: the same, as soon as the next packet has arrived; in the log it is an ordinary place, and the rules of 3 count for places that arrived in any way: arrival is the first time that the block was there. `mix`: the same, in time if the next packet is in time.
What `graph`, `lane` and `who` say does not change.

## 9.2 Who gets it

Not everybody wants twice as much. `jam hello out.bin --who 3`: a packet of kind 3, number 0, content: one byte of abilities, bit 0 = "I understand pieces". The program from last year sends nothing like that; some people have an even older one that sends a hello with L = 0.

    jam send violon.wav out.rec --who 3 --to hello.bin

Their hello has bit 0: with pieces (the first packet has none, there is nothing before it). No bit, L = 0, no such file, or a file that is no good packet: exactly as before, byte by byte. `send` says `400 packets, twice` or `400 packets`.
More bytes or bits in a hello than we know: they do not matter. Kind 3 in a recording is not `kind` any more: it is skipped and counts nowhere.

The old program must hear the same from both.
