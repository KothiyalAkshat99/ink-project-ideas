# Pip

A language as small as the console. One statement in a line, `#` begins a comment.

    const LAST = 63             # a number, or calculated from numbers and constants
    var x = 5                   # at the top: a variable everybody knows, its first value as for const. Without `=`: 0
    var trail[20]               # twenty words, all 0

    fn clamp(v, hi)
      if v > hi
        return hi
      end
      return v
    end

    fn main()
      var speed = 2             # inside a function: only there, from here to the end of its block
      while 1
        if key() & 8
          x = clamp(x + speed, LAST)
        else if key() & 4
          x = x - speed
        end
        trail[frame() % 20] = x
        dot(x, 20, 7)
        wait()
      end
    end

It begins with `main()`; when that returns, it halts.

- Everything is 16 bits without sign, as in the console. `/` and `%` by 0 are its fault.
- Operators, the strongest first: `- ~ !` (in front) · `* / %` · `+ -` · `<< >>` · `< <= > >=` · `== !=` · `&` · `^` · `|` · `&&` · `||`. The same strength: from the left. Comparisons and `!` give 1 or 0. `&&` and `||` look at the right side only if they must, and give 1 or 0.
- Operands and arguments are calculated from left to right; for `a[i] = e` first i, then e.
- Statements: `var`, assignment, call, `if / else if / else / end`, `while / end`, `break`, `continue`, `return` with or without a value (without, and at the end of a function: 0).
- Functions may call themselves and functions further down. A local variable may have the name of one outside; then it hides it. An array index out of range is not checked. Arrays exist only at the top.
- Built in: `wait()`, `halt()`, `key()`, `rnd()`, `frame()` (how many `wait()` Pip has done), `dot(x, y, colour)` (nothing happens outside of 64 x 48), `clear(colour)`, `peek(a)`, `poke(a, v)` (bytes). Each gives 0 if it has nothing to give.

`pebble run GAME.pip ...` and `pebble debug GAME.pip ...` take it as they take GAME.s. `--vars` after a run prints the variables from the top, in the order of the source: `x 63`, `trail 1 2 3 ...`.

**In the debugger**, for Pip:

    > next              goes on to the next line that does something, also into functions
    > break 14          a line number: before the line does something
    > vars              the variables from the top, and then those of this function that exist here, arguments first, in the order of the source: `x 5`. One that is hidden by another of the same name is not shown
    > line              where it is in the source

`next`, `line`, and `run` when it stops at a line, print `GAME.pip:14: the line without the blanks around it`. A line does something if it is an assignment, a `var` inside a function (also without `=`), a call, `if`, `else if`, `while` (each time its condition is calculated), `return`, `break`, `continue`. Not: `end`, `else`, `fn`. When the program has halted: `halt`; after a fault: `fault: division by zero at line 14`.
