# When somebody asks to be forgotten

A source can ask that. Then I burn the paper, and the computer has to do the same.

    magpie forget --store store --source "Մհեր Գ."

- Every note with exactly this source (after taking away spaces at both ends) is gone: not found by any word, not in a number, not in a list.
- And it is gone from the disk. I look with `grep` in the folder `store`: no word that stood only in his notes, no title, no path, no date of his, and his name neither. So nothing in there may be packed or written in code; only the keys of
  docs/LETTERS.md are allowed besides the words themselves, and for his words those are gone too.
- The notes stay where they are until I burn them. If I index again before that, they must not come back. But the store may not keep his name for that either. Keep the SHA-256 of `source: ` and the name, that tells nobody anything.
- What others said about him is theirs and stays.
- It says `forgotten: 4 notes`. A source that does not exist: `forgotten: 0 notes`, and it is remembered all the same.
- It may stop in the middle like `index` (docs/CRASH.md): then `forget` once more finishes it.
- `magpie remember --store store --source "..."` takes it back; the next `index` brings the notes in again.

# `recent` goes

It kept the first lines of what was found. A place I had forgotten myself. I would rather ask again than have a drawer I do not know. `magpie recent` says that it is gone, exit code 2, and a store from before loses what was kept for it as soon
as anything writes to it.
