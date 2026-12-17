# Counters

Now it earns its rent. Ten counters, eight wheels each, `counter 1.1` left to `counter 1.8` right. More hubs:

| Hub | What |
|---|---|
| `counter 3.8` | takes. The digit hole of the column turns the wheel by so much. A blank, a letter's zone, an X: turn nothing. If there are several digits in the column, the highest |
| `minus 3` | takes an x, as pickup does, and with the same complaint. For this card counter 3 subtracts |
| `minor 1` to `10`, `major 1` to `10` | take from card columns. When one of these changes from one card to the next, there's a total. Compared are the holes |
| `total 3.1` to `3.8` | gives, when counter 3 is printed |
| `cr 3.1`, `cr 3.2` | give `C` and `R` when counter 3 is printed and is negative |

And lines that aren't wires:

    counter 3 at minor
    counter 4 at final
    counter 5 at minor keep
    tabulate

* A counter in use is printed at `minor`, `major` or `final`, and then cleared, unless `keep`.
* A change in major is a change in minor too: first the minor totals, then the major ones. After the last card: minor, major, final. Before the first card nothing. Each of them is one line, also if several counters print in it, and no line if no counter prints then.
* `tabulate`: no line for each card, only totals.
* At total time only `total` and `cr` give, all selectors are off, and of the totals only those printed then.

## How the wheels turn

Please do this as the machine did, and not with Python's beautiful integers.

* A counter has eight digits and nothing more. It is cleared to 00000000.
* Adding: the wheels turn and carry. A carry out of the LEFT wheel goes around into the right wheel and adds one there.
* Subtracting IS adding: of the nines. For 00000350 the wheels turn by 99999649. All eight of them, also those without a wire.
* If the left wheel stands at 9, the machine believes it's negative. It prints what is missing to 99999999, and gives `cr`.
* Zeros in front aren't printed. If there's nothing but zeros, the last one is.

So if you take 5 from 5 you get 99999999, and it prints `0 CR`. We had letters from customers about that. And ninety million dollars turned red. Nobody in Dayton had ninety million dollars.

## The board, again

`nothing arrives` and `two givers` are now asked for each moment: while a card passes, and at minor, major, final. Two that meet at a total: `when minor`, `when major`, `when final`. If they meet while a card passes, only that is said, and of the totals the first. A counter that takes nothing: `nothing arrives: counter 3` (once, if none of its wheels ever gets anything, but a single wheel without a wire is fine). `minor` and `major` hubs: `nothing arrives: minor 2`. New order at the end of the list: `total`, `cr`, behind `emit`; `counter`, `minor`, `major` behind `print`; `minus` behind `pickup`. A `total` or `cr` whose counter is never printed gives at no moment, and isn't asked where it goes. Two more at the very end of the list, by number: `counter 3 is never printed` (it's in a wire, but has no `at` line), `counter 4 is printed and takes nothing` (it has one, and no wheel in a wire).
