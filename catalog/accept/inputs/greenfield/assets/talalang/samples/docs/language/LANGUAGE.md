# The pattern language

What a line can be made of. One bol or one `-` is one matra.

| written | means |
|---|---|
| `dha`, `dha!`, `dha?` | a bol, harder, softer |
| `-` | a matra of rest |
| `[a b c]` | all of it in one matra |
| `(a b c)` | together as one thing, no change in time |
| `{a b c}:2` | all of it spread evenly over 2 matras. The number may be a fraction, `:3/2` |
| `x*3` | three times, for any x |
| `let mukhra = dha ti te dha` | gives a pattern a name, on a line of its own; later lines can say `mukhra` |
| `khali(x)` | the empty-hand version: dha becomes ta, dhin tin, dhe te, ge ke (and ধা তা, ধিন তিন, ধে তে, গে কে). Other bols stay |
| `double(x)` | twice as fast, so half as long |
| `rev(x)` | last stroke first; every stroke keeps the time it takes |
| `tihai(x, g)` | x, g matras of rest, x, g matras of rest, x. g may be 0 or a fraction |

Names and bols are letters, digits and `_`, in any script. They do not begin with a digit 0-9. A name must be given before it is used, must not be
the name of a bol, and is given once. Inside brackets a line may go on below like everywhere else, when the lower line begins with a blank.

## Mistakes

I type fast and I cannot read a page of parser talk. One line on the error output, exit code 2, nothing rendered:

    pieces/x.tala:7:12: dah: no bol and no name like that

File, line, column, then what is wrong in words. Lines and columns count from 1, a column is one character (a Bengali vowel sign
is a character of its own). Only the first mistake, from the top of the file and from the left.

| mistake | the column is that of |
|---|---|
| a bol or name nobody knows (also a name used above its `let`) | its first letter |
| a bracket that is never closed | the opening bracket, the innermost one |
| a closing bracket that closes nothing, or of the wrong kind | that bracket |
| empty brackets | the opening bracket |
| `*` with something that is not a number, or 0 | what stands after the `*` |
| `{ }` without `:` | the `{` |
| `khali`, `double` or `rev` with a comma inside | the comma |
| `tihai` without its gap | the t of tihai |
| a name that is a bol, or was given before; a second layer with the same name | the name |
| a bar where no vibhag begins, or inside brackets | the bar |
| a first word that is none of taal, tempo, kit, let, play, layer (or another I ask for later) | that word |
| a `let`, `play` or `layer` with nothing to play | the first letter of the line |
