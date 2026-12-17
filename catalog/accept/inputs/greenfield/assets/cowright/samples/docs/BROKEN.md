# The van

Thursday night the battery fell out of my laptop on the A859. Premiere is on Saturday.

A folder or a pack can be broken now: a line half written, a line in the middle with letters that are not letters, empty bytes, a piece twice, a part of the log gone.

- A line whose CRC is not right, or that is no line of FORMAT.md: passed over. All others count. stderr, each time: `log.jsonl: 2 lines cannot be read` (`1 line`). Exit code as always. For a pack the pack's name.
- What names something that was in a lost line waits, as in TOGETHER.md.
- Nothing is repaired in place: the first command that writes puts the bad lines as they are into `broken.txt` (at its end) and the log has only good ones then.
- **No number twice.** If lines of my log were lost, I do not know how many things I did. Calum may have my thing 57 and I may not. So after damage I go on with a new pen: `eilidh.2:1`, `eilidh.2:2`, ... (`eilidh.3` the next time); in `project.json` `"me": "eilidh.2"`. Everywhere people see `eilidh`. Order by name: by the whole `eilidh.2`. `undo` goes back over both pens.
- The same `id` twice with different contents, the first that came here stays: `eilidh:57 is there twice, and not the same` on stderr. It must not happen, but then I want to know.
- The file that `tidy` wrote is broken: exit 1, says so and which packs could help (nothing guessed). `cowright rescue eilidh/ calum.cow ruaridh.cow`: a new folder's contents from these packs and from what can be read in the log, a new pen. Says `rescued: 1204 things` (all that are there now, waiting or not) and then works like any other.
