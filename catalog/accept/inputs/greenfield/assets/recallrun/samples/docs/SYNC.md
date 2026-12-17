# Phone and laptop

They meet when I find the cable. Once a week. Sometimes over a USB stick that was in neither for a month.

`recallrun sync --with DIR`: DIR is another folder like `me/`: the phone's, or the stick's. After that both logs have the same lines, and both devices the same plan. It prints `12 new here, 3 new there`.

1. The log is all lines of both, each once. The same is only what is the same in every letter. My phone was reset in May and began at phone-1 again. Two lines `phone-1`, both true.
2. After `sync` the log is in order: by the moment, same moment by device (alphabet), then number, then the rest of the line. Both files the same to the byte. This is the one case where the log is rewritten: first a new file beside it, then swapped.
3. `where.txt` too: all lines of both, each once, by the moment.
4. Any order, any number of times, over the stick, with three devices: in the end the same plan everywhere.
5. The battery dies while a line is written. A line that is not one (also the last, without its end) is left out everywhere, and said once on the error output: `me/log.txt:4132: not a review`. In the files after `sync` it is gone.

## Once a day

I do a card on the phone in the tea shop and on the laptop at night. Both `good`. It jumped from 10 days to 62. No. If a card was answered `hard`, `good` or `easy` on a study day, then another `hard`, `good` or `easy` on the same study day counts nothing: not for the interval, not for `answers`. `again` always counts, and after it the next one counts too. The order is that of the moments, not that in which the lines arrive.

## undo

`recallrun undo --at TIME`: my last review on this device that is not undone yet, as if it had never been. It writes `TIME laptop-13 undo laptop-12`. No line disappears. If there are two with this name: the later one that is before the undo. The undo can arrive at a device before the review does. Prints `undone: pulse good`, or `nothing to undo`, exit code 1.
