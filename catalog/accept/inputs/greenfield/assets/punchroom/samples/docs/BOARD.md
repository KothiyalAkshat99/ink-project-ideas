# The board

The tabulator doesn't know what your card says either. You tell it, with wires, on a board full of holes we call hubs. I have worn out the skin on two fingers. A board file:

    # list of sales, red figures to the right
    card 1-20 -> print 1-20
    x 35 -> pickup 1
    card 30-35 -> common 1.1-6
    normal 1.1-6 -> print 30-35
    transferred 1.1-6 -> print 50-55
    emit * -> print 60

| Hub | What |
|---|---|
| `card 1` to `80` | gives what is in the column |
| `x 1` to `80` | gives something only if there's a hole in 11 in the column |
| `emit` and a character | gives it, for every card |
| `print 1` to `120` | takes. A printing wheel |
| `pickup 1` to `8` | takes an x. Then the selector is on for this card |
| `common`, `normal`, `transferred`, selector `.` position, `1.1` to `8.10` | the selector: off, common and normal are one piece of metal. On, common and transferred are. It neither gives nor takes, it only connects |

* As many hubs on the left as on the right, the first to the first. Or one on the left and many on the right: a split wire.
* Wires have no direction. I write the giving side left because I was raised properly, but it isn't needed.
* A hub can be in several lines, then all of it is connected.
* `print` with an x prints `-`.

## punchroom tab D.deck --board F

One line for each card, the wheels side by side, blanks at the end left off. First it looks at the board. If there's something wrong, it prints what, exit code 1, and no card moves.

## punchroom board F

Looks at the board only. `the board is good`, or everything that's wrong, exit code 1. First, with the line, and if there's one of these then nothing further:

    4: no such hub: print 130
    5: 3 hubs to 5
    6: I can't read this

Then, electricity. In this order:

    pickup 2 wants one x and nothing else
    two givers: card 10 and card 30 when x 35
    nothing arrives: print 12
    goes nowhere: card 40

* **pickup**: follow the wires only, not through selectors. There has to be exactly one x and no other giver. If there's a complaint of this kind, nothing further is said, because nobody knows what the selector does.
* **two givers**: two that are connected, by whatever way round. That's the one that smokes. Two wires that meet only when a selector is on are the worst, because you test it with ten cards and it burns on the eleventh. Say when. `when no x` if they always meet or meet with all selectors off. Otherwise: the fewest x that must come, and if there are several such ways the first in the order of columns: `when x 35`, `when x 20, x 35`. Selectors with the same x go together, they can't differ! A selector without a pickup is always off.
* **nothing arrives**: at a print, whatever the x do. If something arrives only sometimes, that's what selectors are for.
* **goes nowhere**: a giver that never reaches a print or a pickup, whatever the x do.

Order inside each kind: `card`, `x`, `emit` (by character, as in ASCII), `print`, `pickup`, and by number. For two givers the first of the two counts first, then the second. Each `emit` in the file with the same character is one hub.
