# Her cousin's voice

Kayla is ten and has read words into my phone for an hour. `voice/` has one WAV per word or phrase, named like it with `_` for blanks: `i_want.wav`. All are 8000 Hz, 16 bit, mono.

`speakboard say TEXT --voice FOLDER --out F.wav`

* The text in small letters; everything that is not a letter, a digit, `'` or a blank ends a part.
* From left to right always the longest recording that fits whole words. A word without any: its letters, one by one, if `letters/a.wav` and so on are there; otherwise it is left out and `no voice for: xyz` is printed, each word once.
* Silence at the beginning and the end of a recording is cut: all samples before the first and after the last whose value is more than 500 (or less than −500). Between recordings 60 ms of silence, between letters 20 ms, where a part ends 350 ms, not at the very end.
* As loud as the loudest: in the end everything is multiplied so that the largest value is 29000 (rounded to nearest, a half away from 0).
