# Art-Net output

Art-Net(TM) Designed by and Copyright Artistic Licence Holdings Ltd. The facts below are from the public Art-Net 4
specification; anything that implements it has to carry that credit (put it in the README).

The nodes in the building take ArtDmx on UDP port 6454. One packet per universe per frame, 530 bytes:

| Bytes | Field | Value |
|---|---|---|
| 0-7 | ID | `Art-Net` and a zero byte |
| 8-9 | OpCode | 0x5000, low byte first (`00 50`) |
| 10-11 | ProtVer | 14, high byte first (`00 0E`) |
| 12 | Sequence | 1-255 per universe, then back to 1; 0 would switch the node's reordering off, never send it |
| 13 | Physical | 0 |
| 14 | SubUni | low 8 bits of the Port-Address: subnet in the high nibble, universe in the low nibble |
| 15 | Net | the net (high 7 bits of the 15-bit Port-Address) |
| 16-17 | Length | 512, high byte first (`02 00`); always the full universe |
| 18-529 | Data | slots 1-512 |

Port-Address = net * 256 + subnet * 16 + uni (net 0-127, subnet 0-15, uni 0-15), from the show's `universe` line.
Within a frame the packets go out in the order of the `universe` lines. The sequence counts per universe: the first
packet of every universe has sequence 1.

The `--artnet FILE` dump is exactly these packets back to back, frame by frame.
