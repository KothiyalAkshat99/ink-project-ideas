# 6. When the controller itself dies

It hangs on the same battery. When it goes dark, the box goes dark. When it comes back it must go on as if nothing had been, because the geyser does not know that the box was away.

`sunhoard control HOUSE --keep FOLDER < readings` keeps in FOLDER what it needs, and writes every switching to `FOLDER/relays.log` as it prints it, one line each, the complete history since the first start. Started again with the same folder it goes on from there: same windows, same states.

The meter helps: after a break it sends the last **300 seconds** again. Readings that are not newer than the last one already dealt with are passed over. So what is kept may be up to 300 seconds old, not older. Then those seconds are lived through again, and what was already switched must not stand in relays.log a second time.

The memory card is a cheap one. When the power goes, the file that was written last can lose its tail, up to 512 bytes, **also if it was written beside and renamed**. Only the last one, and only what was at its end. relays.log can be that file, with the last thirty switchings in it, or what you keep. A controller that then starts from nothing, or not at all, is worth nothing. (Keep two.)

What must come out: relays.log after any number of deaths is, byte for byte, the relays.log of a controller that never died.

## The card wears out

With `--stats` a third line: `files written: 96`: every time a file in FOLDER is opened for writing, or a block of switchings is added to relays.log. For readings of one day not more than 3000 plus two per switching.
