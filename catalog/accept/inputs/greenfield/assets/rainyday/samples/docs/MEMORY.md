# Do not work the same month out twice

`rainyday ideas FILE` may remember what it worked out, in `FILE.memory` next to the file. I can delete that at any time and nothing is lost. If it is broken or from another day it is as good as not there.

`--stats`: as the last line on stderr, `months computed: 14`. A month is computed when the program goes through its earnings, spendings and the rest to get from one month to the next. Looking up a month it knows does not count.

What I expect:

- ideas that start alike share their months. An idea that does something from May on does not work out January again
- nothing changed: 0
- I change one idea from a month on: that idea and the ones that start from it, from that month on
- I change the plan: every idea, but only from the first month in which something is different
- whatever it remembers, the lines printed are the ones it would print without any memory. Always
