# Hands off scene 3

I had rewritten scene 3 and Calum had too, and then everything was there twice, a and b, forty lines.

`cowright lock eilidh/ 3`: the third scene is mine. A thing done: `"do":"lock","scene":` id of the heading's line. It travels in packs. `cowright unlock eilidh/ 3`: only who locked it (exit 1 for others); `"do":"unlock","lock":` id of the lock.
Two locks on one scene: the one with the lower count holds, same count: by name; the other one counts when the first is gone.

Which lines are in it: from its heading to the next heading, as the play stands here now. A line that is cut: where it stood. The top, before any scene, cannot be locked.

While a scene is somebody else's, `add` behind one of its lines, `change`, `cut`, `choose`, `move` (from it or into it) do not happen. They are not lost: they go into `waiting.jsonl`, a line each like the log, but without `id` and `count`. The command says `scene 3 is calum's, this waits` (exit 0). `show` does not show them.
When `join` brings the `unlock`, everything in `waiting.jsonl` is done, in order, each with its own next id and count, with the `after` and `over` it had. What is in a scene that is still locked goes on waiting. `join` then says `12 new, 2 waiting done`.

What others did before they heard of the lock counts as always.

`cowright locks eilidh/`: `3  # 3. The kitchen  calum`, by number, then, if something waits, an empty line and `2 things wait`. Nothing: `no scene is locked`.
