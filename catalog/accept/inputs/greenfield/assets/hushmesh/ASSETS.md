# hushmesh assets

Own work, CC0. Invented people, keys made from a seed (they protect nothing), no downloads.

Regenerate from this folder: `python3 gen/make.py` (half a minute; seeded, the messages are written by `gen/ref.py` with a seeded source of random bytes), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product; some minutes). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (11) | Naseem's rules: start, wire, groups, order, small, out, quiet, hostile, tongues, v2, handover | s1-s10 | written |
| `samples/notes/*.txt` (10) | why they are back | one per session | written |
| `samples/cards/`, `evening/`, `winter.hm`, `strange/`, `urdu.txt`, `haji/` | cards, three phones of one evening with their keys, old messages, two hostile sticks, phrases, an old phone's stick | s2-s4, s7-s9 | make.py |
| `check_inputs/keys/` | nine invented people: private keys, cards of version 1 and 2 | all | make.py (seed 2027) |
| `check_inputs/s1/` ... `s10/` | scenes (`*.scene`, small scripts of phones that meet) and the sticks they use | each session | make.py |
| `check_inputs/tools/hmwire.py` | docs/WIRE.md in plain Python (Ed25519, X25519, HKDF, AES-GCM), checked against published test vectors and against another library; slow, for tests only | all | written |
| `check_inputs/tools/onlooker.py` | prints what somebody with a given key can read from sticks, also as an old program | s1, s2, s5, s7, s9 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
