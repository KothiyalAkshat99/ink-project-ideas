# Where did it come from?

    brewkin why FILE --until T --product P

Of everything of P that was made between 0 and T: which reaction made how much of it?

    made 0.734500
    path2  0.612000  83.3%
    path1  0.122500  16.7%
    used 0.100000
    waste  0.100000  100.0%

For each reaction that makes P the integral over time of its rate, times the number in front of P; the greatest first, those that are the same in the order of the file. Under `used` those that use P. A reaction with P on both sides counts with the difference. Two spaces between columns, amounts with six digits, a thousandth right. Names as in docs/NOSWEEP.md, otherwise `line 7`. Zero ones are not listed. If nothing is made `made 0.000000` and no lines, also for used.

# What would happen without it?

Making the most is not the same as driving. `--drivers`: for each reaction of the network how much the amount of P at time T changes if its rate constant is a little greater:

    s = (k / P) dP/dk

that is the per cent of change in P for one per cent in k. All reactions, `path2  0.8123` with four digits after the point, the greatest without sign first. Right to 0.001. `-0.0000` is written `0.0000`.

For a network like relay/ the first list names the last step of the way, and the second one the step that is slow.
