# magpie assets: Anahit's notes/, floppies/, keys/ and docs/

Everything is own work (CC0), nothing is downloaded. People, notes and newspaper pieces are invented; places and events everybody knows (the earthquake of 1988, the dark winters, the Yerevan metro)
are real and only mentioned in passing. `check_inputs/tools/bank.py` holds about 170 sentences in Armenian, Russian and English, written for this card; the notes are put together from them by a seeded script, eight
notes are written by hand in `gen/make_notes.py`. The ARMSCII-8 table in `docs/OLDLETTERS.md` follows the Armenian standard; ten code points at its edge are written down as the page says them.

- `python3 gen/make_notes.py [OUTDIR]` writes notes, floppies and the small folders of the checks.
- `gen/refmagpie.py` is a reference with a real store on disk; `python3 gen/make_truth.py [OUTDIR]` makes `truth/` with it (half a minute, it indexes the newspaper once).
- `check_inputs/tools/make_archive.py OUT COUNT SEED` writes the newspaper (20,000 small files, about 8 MB) when a check needs it; it is not committed. `letters.py` is a second, separately written version of
  the keys, `magcheck.py` stops the program at every step, looks for traces and counts bytes read.

| File | What it is | Session |
|---|---|---|
| `samples/docs/FIND.md`, `samples/notes/` | a note, a word, points, order; 298 notes from 1988 to 2008 | s1 |
| `samples/docs/OLDLETTERS.md`, `samples/floppies/` | KOI8-R, Windows-1251 and ARMSCII-8; three disks | s2 |
| `samples/docs/LETTERS.md` | one key for four spellings | s3 |
| `samples/docs/QUERY.md` | phrases, years, sources, `recent` | s4 |
| `samples/docs/CRASH.md` | bringing a store up to date, stopping in the middle | s5 |
| `samples/docs/SCREEN.md`, `samples/keys/morning.txt` | the screen | s6 |
| `samples/docs/FORGET.md` | a source is forgotten, `recent` goes | s7 |
| `samples/docs/LIKE.md` | notes that remind of a note | s8 |
| `samples/docs/ARCHIVE.md` | the newspaper and how much may be read | s9 |
| `samples/docs/BOTH.md` | several stores at once | s10 |
| `check_inputs/` | another folder in two states, other disks, keys, tools | checks |
