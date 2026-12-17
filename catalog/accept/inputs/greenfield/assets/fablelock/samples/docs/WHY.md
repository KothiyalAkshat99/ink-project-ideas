# Why can nobody get there

`fablelock why STORY ENDING`

    home: yes, in 14

or, when no script reaches it, `no` and the reasons, two spaces deeper each time:

    together: no
      at quay: never
        exit north from gare: have ticket: never
          take: see ticket: never
            nothing does that
          do "buy ticket": not is strike: never
            do "offer tea": at kitchen + see driver: never together
      have ticket: never (above)
      see nour: never
        do "post letter": happens, then at quay: never (above)

(the second draft, after I had moved the tea into the kitchen and not the driver)

**Conditions** are written as in the story (`have ticket`, `not is strike`), and the place of an ending, exit or `do` is the condition `at PLACE`, before the others.
A condition is `never` when it is not so in any situation that can come up.

**What is said about an ending, an exit or a `do`:**

1. If some of its conditions are never so, those, in their order.
2. If each can be so but not all at once: the smallest group that never is, `have ticket + see driver: never together`. Several of the same size: the one
   whose first condition comes first, then the second, and so on.
3. If it can happen: `happens`. If its conditions are so sometimes, but an ending or a `do` with the same words further up is always faster: `always too late`.

Under the ending each reason has its own line. For an exit or `do` they are on one line, separated by `, `, and each `never` is explained below it.

**Below a `never`** comes everything in the story that could make it so, in this order, the exits and `do` from the top of the file:

| never | what could |
|---|---|
| `at P` | `exit WAY from PLACE` that lead to P, then each `do` that `goes P` |
| `have T` | `take`, which has the one condition `see T`; each `do` that `gives T` |
| `see X` | `lies in PLACE`, with the one condition `at PLACE`, if it is somewhere at the beginning; each `do` that `puts X in PLACE`, and when that one happens, `, then at PLACE: never` if that is so |
| `is F` | each `do` that `sets F` |
| `not is F` | each `do` that `clears F` |
| others | nothing |

If there is nothing: `nothing does that`. Every `never` is explained once, the second time it has ` (above)` behind it and nothing below. From the
top down, each explained completely before the next line; if one of a line's reasons got its explanation inside an earlier reason of the same line, it is not
repeated.
