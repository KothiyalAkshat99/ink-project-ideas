# The bank's loan

    uva 1.612,35
    owe flat 48.250,00 UVA at 4,9% for 240 months from 2027-02

A debt is not in pesos. It is in UVA, units whose price follows inflation: `uva` is the price of one in the start month, and every month it grows by that month's `prices` percentage, rounded to two decimals, halves up, exactly like the index but by itself.

The debt is paid in equal instalments in UVA (the French system). Everything in UVA has two decimals, halves up:

- monthly rate i = yearly rate ÷ 12, not rounded. Instalment = debt × i ÷ (1 − (1 + i)^−months), rounded once. At 0%: debt ÷ months.
- each month: interest = what is left × i, rounded; capital = instalment − interest; what is left goes down by the capital
- in the last month the capital is everything that is left, so it ends at exactly 0,00
- pesos of the month = (interest + capital) × price of the UVA that month, to the centavo, halves up. It is paid after the other spending.

`from M` is the month of the first instalment (without it: the start month). `owe` and `uva` lines may stand in a plan; under an idea, `add owe ...`.

`rainyday debt PLAN NAME` (or `FILE:IDEA`), the months of the plan in which it is paid:

    2027-02  interest 197,02  capital 118,74  left 48.131,26 UVA  at 1.703,90  pays 538.023,46 pesos

A debt without a `uva` line is an error.
