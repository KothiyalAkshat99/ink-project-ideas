# chordcoach assets (more50 card #39)

Everything is own work (CC0), written for this card; no downloads, no hymn and no real person's song. Docs, notes, songs and answers in `samples/` are hand-written.
The notation is the public one of Tongan church choirs (numbers 3 to 9, a struck number for a half tone, `:` and `/` between beats, `-` for a tone that goes on); checked against the article "Tongan music notation" in Wikipedia. How it is typed in a file, the octaves of the voices, the rules of harmony and the marking are Tevita Moala's own docs, and the checks rest on those.
Expected outputs come from the reference model `gen/chordref.py` (Python standard library). `check_inputs/tools/songlib.py` has the notation and the rules a second time, for the judges.
Tevita Moala, his choir and his singers are invented. The two lines of Tongan in `songs/morning.song` are simple words, not a quotation.

Regenerate: `python3 gen/mkdata.py .` from this folder (some minutes; rewrites `truth/` and `check_inputs/` except `tools/`; `-v` prints all outputs). It also runs every judge on the reference.

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how he wants it, one doc per topic | the session that names it |
| `samples/songs/` | six small songs, typed by different people | s1, s3 to s5, s7, s8, s10 |
| `samples/heard/`, `samples/rules/` | what two singers wrote; the rules of another church | s7; s8 |
| `samples/notes/` | notes from the hall | all |
| `check_inputs/s1` .. `s10` | songs, lists of tones, tunes with and without a way, spoiled songs and answers, rule files, tables of commands | same |
| `check_inputs/tools/many.py`, `mistakes.py` | run a table of commands | s1, s3 to s8, s10 |
| `check_inputs/tools/sound_judge.py`, `tapes_judge.py` | measure WAV files | s1, s3, s6, s10 |
| `check_inputs/tools/sight_judge.py`, `parts_judge.py`, `year_judge.py`, `songlib.py` | lines, four voices, a year; notation and rules a second time | s2; s5, s8; s9 |
| `truth/` | expected prints | s1, s3 to s5, s7, s8 |
| `gen/` | generator and reference model | never staged |
