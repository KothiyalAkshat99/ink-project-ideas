# The dollars in the drawer

    dollars 1.200
    dollar 1.480 pesos +1,5%
    dollar +6% from 2027-10
    earn translations 250 dollars from 2027-03
    buy 100 dollars with 30% on top
    sell dollars when short

- `dollars` is what we have on the first day. `dollar` is the price of one in the start month and how much it climbs every month (rounded to the centavo each month, halves up, and on from there). `dollar +6% from M`: from that month on it climbs by that. An idea can say `set dollar +3%` or `... from M`.
- Any earn, spend or once line may be in dollars. They go in and out of the drawer. Nothing is changed into pesos by itself.
- `buy N dollars`, every month, `from M` if written: costs N × price × (1 + what comes on top) pesos, rounded once, after the spending and the debts.
- `sell dollars when short`: last thing in the month. If the pesos are below zero, sell the **smallest** number of dollar cents whose pesos (cents × price, to the centavo, halves up) bring the account back to zero or above; or everything, if that is not enough.

Inside a month things happen in this order: what we earn, in the order of the file; what we spend; debts; buying; selling.

As soon as there are dollars, `run` shows them: `2027-01  412.000,00 pesos  1.300,00 dollars`.

## Where did July go

`rainyday month PLAN 2027-07`: every movement of that month in that order, then what is left.

    + 1.450.000,00 pesos  flor
    - 610.000,00 pesos  rent
    - 538.023,46 pesos  flat
    - 192.400,00 pesos  dollars-bought
    + 100,00 dollars  dollars-bought
    = 301.576,54 pesos
    = 1.300,00 dollars

Sold dollars are `dollars-sold`, first the dollars, then the pesos. The dollars line at the end only if there are any.
