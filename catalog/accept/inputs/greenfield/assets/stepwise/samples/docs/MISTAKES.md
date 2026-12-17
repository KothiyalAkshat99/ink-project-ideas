# Mistakes

They are thirteen. The first message they ever get from a computer decides whether they come back on Thursday.

    price.step:5:20: I do not know the name `prize`.
        set total to total + prize
                             ^^^^^
        Did you mean `price`?

1. One mistake at a time, the first one in the file. (A mistake while it runs: the one that happened.)
2. `FILE:LINE:COLUMN:`, columns counted in characters from 1. **The place is the thing that is wrong.** If something is missing, the place is the first character after the last thing that is right.
3. Then the line, then `^` under it, then, if there is one, what they probably meant, in `` ` ``, so that they can type it.
4. Words of thirteen-year-olds. Never: token, syntax, parse, unexpected, expression, undefined, null, invalid, argument, string, boolean, operand, NaN, exception, stack.

## What I see most, and where it is

| They write | Place | It must say |
|---|---|---|
| a name that gets no value anywhere (in the program, or in the own word) | the name | the nearest name, if there is one |
| `sya "hi"`, `Say "hi"` | the first word of the line | `say` |
| `set total = 5` | `=` | `to` |
| `if total = 5` | `=` | `is` |
| `set total price to 5` | `price` | `total_price` |
| `set price to 1,000` | `,` | `1000` |
| `repeat 3` | behind the 3 | `times` |
| `say "hello` | the `"` | `"` |
| `say “hello”` from a phone | the first `“` | `"` |
| `set x to (3 + 4` | the `(` that is never closed | `)` |
| `set end to 5` | `end` | `end` (that it is a word of the language) |
| a block without `end` | the line that begins the block, its first word | `end` |
| `end` or `otherwise` that belongs to nothing | its first word | |
| `set x to 4 +` | behind the `+` | |
| a text plus, minus, times ... a number, or `<` with a text | the sign between them | both values |
| `1 < a < 3` | the second `<` | |
| divided by 0, also `remainder` | the sign | |
| `basket[7]` when it has 3 things | the `[` | `3` |
| a condition that is not yes or no, `repeat` with half a round, a number where a list should be | the first character of that value | |

* Nearest: the fewest changes of one letter (put in, take out, replace, swap two neighbours), small and capital letters are the same here; at most 2, at most 1 if the word they wrote has three letters or fewer; if two are equal, the one that comes first in the program (words of the language: in the order of docs/LANGUAGE.md).
* Which block has no `end`? They do not count, but they indent. Going down from the top: if a line stands no further right than the line that begins the innermost open block, and it is not `end` or `otherwise`, then this block is the one; also if it is an `end` or `otherwise` that stands further left than that line. If that finds nothing, or no line of the program begins with a blank: the innermost open block at the end of the file.
  A line with a mistake in its first word (`ened`, `whlie`) counts as what they meant.
