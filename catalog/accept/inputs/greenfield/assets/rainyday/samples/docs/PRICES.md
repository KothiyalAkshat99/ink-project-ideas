# When prices do not sit still

    prices 2,8%
    prices 1,5% from 2027-06
    earn flor 1.450.000 pesos, follows prices every 3 months, with aguinaldo
    spend rent 610.000 pesos, follows prices every 4 months, until 2027-11
    spend food 720.000 pesos, follows prices
    earn classes 90.000 pesos, from 2027-03

Behind the amount, separated by commas, in any order:

- `from YYYY-MM`, `until YYYY-MM`: first and last month in which it happens.
- `with aguinaldo`: in June and December half of that month's amount on top (halves of a centavo up).
- `follows prices`: the amount grows with the price index. `follows prices every 3 months`: it is looked at again only every third month and stays in between. That is how salaries and rents work, and where we lose.

**The index.** 100,00 in the start month. Every following month it is the last month's index plus that month's `prices` percentage, **rounded to two decimals, halves up**, and the next month goes on from the rounded number. `prices P% from M`: from that month on (the
change that belongs to month M is the step from the month before to M). No `prices` line: 0%.

**An amount that follows.** The number in the file is the amount in the month after `from`, or in the start month if there is no `from`. In month k it is that number × index of k ÷ index of that month, to the centavo, halves up. With `every 3 months`, k is
the last month that lies a multiple of 3 after that month.

A percentage has a comma and at most two decimals. It may be negative (`-0,5%`).
