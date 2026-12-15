# cdl verify

Version 1, March 2026.

`cdl verify --reg REG` reads register.cdl from the first line to the last and stops at the first record that fails.
It never changes anything in the folder.

Output, one line on stdout:

- `OK entries=N checkpoints=C head=H` (exit 0): N = number of entry records, C = number of checkpoint records (there
  are none yet: the signing work adds them; print 0), H = the `hash` of the last record (64 zeros for an empty or
  missing register).
- `FAIL line=L seq=S reason=R` (exit 1): L is the line number in the file (from 1), S is the `seq` written on that
  line, or `-` when it is not a number (or the line is not valid UTF-8).

Checks for each line, in this order (the first that fails is the reason):

1. `SYNTAX`: not valid UTF-8, not exactly 17 fields, `seq` not digits, `at` not `YYYY-MM-DDTHH:MM:SSZ`, unknown kind,
   `prev` or `hash` not 64 lower-case hex digits. (A line ending in `\r` has a broken `hash`.)
2. `SEQ`: `seq` is not the previous record's seq + 1 (the first must be 1).
3. `LINK`: `prev` is not the previous record's `hash` as written (64 zeros on the first line).
4. `HASH`: `hash` is not the SHA-256 of the line up to the last `|`.
