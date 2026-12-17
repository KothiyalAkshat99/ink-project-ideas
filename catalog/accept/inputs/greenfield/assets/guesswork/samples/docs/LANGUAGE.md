# The language

    # the question from Monday's consultation
    dengue ~ flip(0.12)
    fever  ~ if dengue then flip(0.9) else flip(0.2)
    rash   ~ if dengue then flip(0.5) else flip(0.05)
    observe fever
    observe rash
    ask dengue

One statement per line. `#` starts a comment. A line that begins with `then`, `else`, `and` or `or` belongs to the line before; inside ( ) a statement may run over
several lines. Names: letters of any alphabet, digits, `_`, not starting with a digit. A name has to be defined above the place where it is used.

| statement | |
|---|---|
| `NAME ~ DISTRIBUTION` | a thing we do not know |
| `NAME = EXPRESSION` | a thing that follows from others |
| `observe EXPRESSION` | we have seen that this is so (yes or no) |
| `ask EXPRESSION` | what do we know about it now |

**Distributions**

- `flip(P)`: `yes` with probability P, otherwise `no`
- `pick(mild: 7, bad: 2, severe: 1)`: one of these words or numbers, with weights; they need not add up to anything. Words are made known by writing them here; a number may also be worked out (`x - 1: 2`), and the same value twice counts together
- `roll(A..B)`: every whole number from A to B, all the same
- `count(N, P)`: how many of N independent flips with P come out yes
- `if C then DISTRIBUTION else DISTRIBUTION`, also nested

**Expressions**: `yes`, `no`, numbers (`3`, `0.12`), words, names; `+ - * /`; `== != < <= > >=`; `and`, `or`, `not`; `if C then E else E`; brackets. `not` binds tighter
than `and`, `and` tighter than `or`; comparison tighter than `not`. P, N, A and B are expressions too.

# What `guesswork run MODEL.gw` prints

    ask dengue
      yes 0.859873
      no 0.140127
    seen 6.280000e-2

For every `ask`, in order: the line as it stands in the file (without comment and outer spaces), then the values that are possible, two spaces in front, one space between, six digits after the dot.
Order: `yes` before `no`; numbers from small to large; words in the order in which they first stand in the file. A value that is impossible is left out; one that is only very unlikely stays, with `0.000000`.

If anything was observed, at the end `seen` and the probability of seeing all that, before knowing anything: six digits after the dot and a power of ten.

If the observations cannot all be true: `these observations cannot all happen` on stderr, exit code 1.
