# No locks

`lock`, `unlock`, `locks` are gone (exit 1, one sentence). Nothing waits for anybody any more.

But there are folders from before, with locks in the log and things in `waiting.jsonl`, and Calum's program is the old one for a while yet. So:

- `project.json` with `"format": 1` is opened by every command. `lock` and `unlock` in a log or a pack stay where they are, are packed on, and do nothing.
- What waits in `waiting.jsonl` was written by somebody who was told it is not lost. It is done at the first command that opens the folder, in its order, with ids and counts as always. Then the file goes. Never twice: also not if the program is killed between two steps. (The thing done gets `"waited": n`, its line in the file, from 1. What is in the log already with that number is not done again.)
- The folder is then `"format": 2`.
- Higher than the program knows: exit 1, `this folder is from a newer cowright`, nothing is touched.

## history

`cowright history eilidh/ --line 13`: who did what to this line, oldest first (by count, then name):

    ruaridh wrote: MOIRA: Then we wait.
    calum changed it: MOIRA: Then we swim.
    eilidh moved it
    calum cut it
    eilidh changed it: MOIRA: We swim.

`undo` things as what they are. And for a heading the old locks: `calum locked the scene (that was possible then)`, `calum unlocked the scene`. `--cut` in place of `--line N`: all lines that are cut now, by place: the words they had last and who cut them: `CALUM: No.  [cut by eilidh]`. (Several versions were cut: the first. Several cuts: the one with the highest count.)
