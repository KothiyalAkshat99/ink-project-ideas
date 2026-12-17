# Where an answer comes from

    guesswork why MODEL.gw

For every `ask`, one after the other: the answer as `run` prints it, then one line per observation that was made, the most important first:

    ask dengue
      yes 0.859873
      no 0.140127
      without line 6 `observe rash`: 0.479591 -> yes 0.380282, no 0.619718
      without line 5 `observe fever`: ...

- "Without" means: the whole model worked out again as if this one observation had never been made, all others in place.
- The first number is how far the answer moves: half the sum of all the differences between the two answers.
- Values as in an answer, with commas; one that is only possible in one of the two counts as 0 in the other and is left out where it is 0.
- Order: the largest move first (the exact one, not the six digits), equal ones by line.
- An observation inside `for` is one per round: `without line 9, p=3 \`observe fever[p]\`: ...`, with two loops `without line 9, r=1, c=2 ...`. For equal moves the round that came first is first.
