# Maths

Between two `$` stands maths, written the way people type it:

    $x^2 + 3/4 = 2b$     $√{b^2 − 4ac}$     ${a + b}/{2c}$     $H_2 O$

Letters, numbers, operators. `^` raises, `_` lowers, `/` is a fraction, `√` a root; each takes the next single thing: a number, a letter, a
root, something in round brackets, or a group in `{ }`. They work from left to right: `1/2/x` is one half over x. Things side by side are
multiplied, blanks between them mean nothing, and two numbers never stand side by side. `-` is the same as `−`.

## In braille

In front `;;` if the cells hold no blank; otherwise `;;;` in front and `;'` behind.

| print | cells | | print | cells |
|---|---|---|---|---|
| numbers, letters, ( ) | as in docs/SIGNS.md | | = | ` "7 ` |
| + − | `"6` `"-` | | < > | ` @< ` ` @> ` |
| × ÷ · | `"8` `"/` `"4` | | ≤ ≥ | ` _@< ` ` _@> ` |
| π θ α β λ μ | `.p` `.?` `.a` `.b` `.l` `.m` | | ≠ ≈ | ` "7@: ` ` _9 ` |
| Δ Σ | `,.d` `,.s` | | | |

The signs of comparison have a blank on both sides, nothing else has.

* A fraction of two whole numbers is one number: 3/4 `#c/d`. Every other fraction is `(` top `./` bottom `)`: x/2 `(x./#b)`.
* A root is `%` inside `+`.
* Raised `9`, lowered `5`, then the thing itself if it is one number, letter or root, otherwise `<` thing `>`: x² `x9#b`, 2^{n+1} `#b9<n"6#a>`.
* A group's own braces are written `<` `>` only where they still hold something together; round a single thing, at the top and bottom of a
  fraction and under a root they are gone.
* After a number a small a to j needs `;`: 2b `#b;b`.

A line is divided at the blanks of maths as at any other blank.

## Back in print

`dotwise read` gives maths back between `$`, in one tidy way of writing: one blank on each side of every operator and comparison (none after a − at the very
beginning of the maths, a bracket or a group), no other blanks, − for minus, and braces only round more than one thing, or round a
fraction, or round something raised or lowered that itself stands after `^`, `_`, `/` or `√`. So `$x^{2} +{1/2} y$` comes back as `$x^2 + 1/2y$`.
