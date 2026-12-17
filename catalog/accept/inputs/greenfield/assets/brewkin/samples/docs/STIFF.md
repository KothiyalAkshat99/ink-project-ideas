# Fast and slow together

Robertson's three reactions, 1966: one takes a tenth of a millionth of a second, one a minute, and I want to see a day. A method that goes forward step by step with what it knows has to take the smallest step all day long. One has to solve an equation in each step instead, with the matrix of all derivatives.

- `brewkin run FILE --until T --at 0.4,4,40,4e5`: lines for these times instead of `--every`.
- `--stats` prints at the end on stderr `stats: steps=512 rates=1890`: steps that were tried, also those that were thrown away, and how often the rates of all reactions were worked out for some amounts, also for a matrix by differences.
- For the files in stiff/: not more than 5000 steps and 50,000 rates, at any time span, and right to a thousandth of the value or 1e-10, whichever is more.
- An amount that is a little below 0 is a mistake of the method and not chemistry: it is printed as 0 if it is closer to 0 than 1e-12, and otherwise the step was too long.
