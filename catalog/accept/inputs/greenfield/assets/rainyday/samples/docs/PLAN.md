# A plan

A plan is a text file, one line per thing that happens to our money. `#` starts a comment, empty lines say nothing.

    start 2026-12
    months 18
    pesos 640.000
    earn flor 1.450.000 pesos
    spend rent 610.000 pesos
    spend winter-gas 64.000 pesos in 5 6 7 8
    once 2027-02 spend school 420.000 pesos

- `start` is the first month, `months` how many we look ahead (12 if the line is missing), `pesos` what is in the account on the first day.
- `earn NAME AMOUNT pesos` and `spend NAME AMOUNT pesos` happen every month. `in 5 6 7 8` behind it: only in those calendar months. `once YYYY-MM` in front: in that month only. A name is one word and is used once.
- Amounts as we write them here: `1.450.000`, `1450000`, `1.450.000,50`. Points are for the eye, the comma is for centavos. `1,450,000` is not an amount.
- A line nobody understands stops everything: file, line number, what it was (`casa.plan line 7: not understood: ...`), exit 1. I prefer that to a nice wrong number.

## run

`rainyday run PLAN`: what is in the account at the end of every month, then the worst moment.

    2026-12  985.000,00 pesos
    2027-01  -12.400,00 pesos  SHORT
    ...
    lowest: -12.400,00 in 2027-01

Always with points and two decimals. A month that ends below zero gets `  SHORT` and the sum goes on from there. Lowest: the earliest one if there are two.
All amounts are whole centavos. Nothing is ever kept in a float.
