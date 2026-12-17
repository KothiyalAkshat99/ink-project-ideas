# Indexing again, and again

`magpie index notes --store store` on a store that exists brings it up to date: notes that are new, changed (other size or other content) or gone. Notes that did not change are not read into words again. It says on stderr what it did:

    new: 2, changed: 1, gone: 0, same: 311

# And when it stops in the middle

The laptop is as old as my grandson. It can stop at any moment. Then, without repairing anything:

- `find` works at once and shows, for every note, either what was known before or what it is now. Never both, never twice, never half.
- The next `index` finishes the work, and then everything is as if it had never stopped.
- It leaves nothing lying around: after a finished `index` the folder `store` is not bigger than one that was made fresh (a tenth more is fine).

To try it: with `MAGPIE_STOP_AT=k` in the environment the program ends at once, exit code 75, right before its k-th change to the folder `store`: opening a file for writing, every write to it, renaming, deleting. If there are less
than k changes it ends normally.
