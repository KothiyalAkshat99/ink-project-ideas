# When it takes a week

    tilewright count large.tile --state large.state

The power fails here in winter. So: from time to time what has been done so far is saved in the file behind `--state`, and the same command goes on from there. At the end the same two numbers as without any interruption.

- At most a hundredth of the work, or 200,000 nodes if that is more, may be done twice after each interruption.
- When it is finished the file stays and the command says the result at once.
- A kill at any moment, also while the file is being written: the file that is there is always a whole one, the old or the new. Nothing else is left lying around at the end.
- A state that belongs to another puzzle (the content counts, not the name), or is damaged: exit code 2, one sentence that begins with the name of the file, and the file is not touched.
- `--stats`: last line on stderr `stats: nodes=N now=M`: nodes of the whole search, and those that this run has done itself. A node is a situation that was looked at.
- For trying it out: with `TILEWRIGHT_STOP=k` in the environment the program ends like killed, at the k-th of these moments, counted in this run: half of a new state is written; all of it is written; it has taken the place of the old one; then again half of the next one, and so on. `TILEWRIGHT_EVERY=n`: save after about n nodes instead of what you think best.
