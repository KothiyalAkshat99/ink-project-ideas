# Light went

notes/light.txt. The power went while KiCad was saving. Half a board in git, merged, pushed. It opened on Halima's machine because the merge had made something of it that opens, without the lower half.

## A file that is broken

is never merged, shown or compared. Exit 2, one line on stderr: the path, `: `, what is wrong. Nothing is written, no `.conflicts`, OURS keeps every byte. Broken is:

- brackets that do not come out even, or anything behind the last one; a string without an end; a bracket without a word at its start
- an empty file; a file that is not UTF-8; a NUL in it
- neither `kicad_pcb` nor `kicad_sch`, or the three files not of the same kind
- lines of git in it: `<<<<<<<`, `=======`, `>>>>>>>` at the start of a line
- more than 200 brackets deep. KiCad uses 12. Somebody sent us 100,000; that is no reason to crash
- the same id on two things; in one footprint the same id on two pads
- one of `footprint segment arc via zone symbol wire junction label no_connect gr_line gr_text` directly in the file without an id, or an id that is not 8-4-4-4-12 hex
- on a board: a number twice in the net table, or a name; something on a net number that is not in the table; a pad whose name for the net is not the one in the table
- an `at`, `start`, `end`, `mid`, `center`, `xy` whose values are not plain numbers (`nan`, `1e999`, `12mm`), or are beyond 10000 mm
- no version, or one we do not know (docs/KICAD8.md)

What is not broken: things KiCad wrote that kimerge does not know. They go through. Windows line ends. A byte order mark in front.

If several things are wrong: the first one you find.

## Light goes while kimerge writes

OURS, `.conflicts`, `kimerge.settled`: each one is either as before or complete, at every moment. And never a merged OURS with conflicts in it without its `.conflicts`: a board that looks finished.

To try that without waiting for the light: `KIMERGE_LIGHT=k` in the environment, and kimerge stops dead just before its k-th change on the disk (creating, writing, renaming, deleting a file), as if killed, exit 99, nothing tidied up.
Counting from 1. When the light comes back I call the same merge again, with OURS as I find it. It has to come to the same end, rest from before or not. `settle` the same.

## Again, for the hook

`kimerge check FILE...`: for each file in order, `FILE: ok`, or the path and what is wrong, on stdout. Exit 2 if one is broken. On a board also: two footprints with the same reference, `two R9`; a zone whose `net_name` is not its net. These
two do not stop a merge, they are somebody's work in progress; `check` says them, and exit is 1 if there is nothing worse.
