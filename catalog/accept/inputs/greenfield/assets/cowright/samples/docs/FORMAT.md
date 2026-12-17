# What is in the folder

Never the play. Always what was **done**, each thing once, in the order in which it came here. The play is worked out from that. I rewrite constantly; I want to know what I had.

`project.json`: `{"format": 1, "me": "eilidh"}`.
`log.jsonl`: one line per thing done: 8 hex digits (CRC-32 of the rest of the line as UTF-8), one blank, a JSON object:

    6f1c02aa {"id":"eilidh:1","count":1,"do":"add","after":"","text":"# 1. The slip"}
    0b77e913 {"id":"eilidh:2","count":2,"do":"add","after":"eilidh:1","text":"MOIRA: Is it running?"}
    91d0c3f5 {"id":"eilidh:3","count":3,"do":"change","line":"eilidh:2","over":["eilidh:2"],"text":"MOIRA: Is it running the day?"}

- `id`: who, and the how many-th thing this person did: 1, 2, 3, ...
- `count`: one more than the highest count in this folder at that moment.
- `add`: a new line. Its id is the id of this thing. `after`: the **place** behind which it stands. A place is the id of an `add` or of a `move`. `""`: the top.
- `change`: `over`: the versions of the line that stood there when I changed it. A version is the id of the `add` or `change` that wrote it.
- `cut`: `line`, `over` as above.
- `move`: `line`, `after`: the line's new place is this thing. The old place stays, empty.

Order of places: behind a place come the places that name it in `after`, each followed at once by everything behind itself; of several with the same `after` the one with the higher `count` first; the same count: by name. A line stands at its latest place: highest count, same count: the name later in the alphabet.
`move` of a scene: one `move` for each of its lines, each behind the place of the one before.

Fields I do not know: keep them.
