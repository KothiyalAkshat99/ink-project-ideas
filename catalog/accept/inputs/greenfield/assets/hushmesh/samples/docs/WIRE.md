# What goes through other people's hands

Version 1. Fixed. Every phone and every program has to agree on this, so nothing here is up to you. Only ordinary things from a standard library: Ed25519, X25519, HKDF-SHA-256, AES-256-GCM, SHA-256. If you feel clever, stop.

Numbers are big-endian. Hex is lower case.

**Keys.** `HOME/me.key`, text, made by `start`: three lines `name naseem`, `sign <64 hex>` (Ed25519 seed), `box <64 hex>` (X25519 private key). Never leaves the phone. If the file is there already and nothing else is, `start HOME NAME` uses it (that is how I restore one).

**Card.** One line: `hushmesh-card 1 naseem <sign public key, 64 hex> <box public key, 64 hex>`.

**Stick** (what `carry` writes): the 4 bytes `HMS1`, then any number of: length (4 bytes), envelope.

**Envelope**, open message or group message:

| bytes | |
|---|---|
| 2 | `HM` |
| 1 | version: 1 |
| 1 | type: 0 open, 1 group |
| 8 | epoch (type 0: zeros) |
| 32 | sign public key of the author |
| 12 | nonce (type 0: random too) |
| rest | body; type 1: AES-256-GCM of the body under the epoch's key, tag at the end; the additional data are the 56 bytes before |
| 64 | Ed25519 signature over everything before |

**Body**: JSON object, UTF-8: `n` name of the author, `t` time `2027-01-10 05:12`, `k` kind (`say`, `help`, `calm`, `seen`, later more), `x` text, `c` the how many-th message of this author on this phone (1, 2, ...), `after`: list of ids (see ORDER.md; may be missing), `q`: list of ids a kind speaks about. Unknown fields and unknown kinds: keep and carry, do not show. `n`, `t`, `k`, `x`, `c` are always there.
**Id** of an envelope: the first 16 bytes of its SHA-256, hex.

**Key letter**, type 2. It starts an epoch, a time in which a group has one key. Whoever founded the group writes it:

| bytes | |
|---|---|
| 2, 1, 1 | `HM`, 1, 2 |
| 8 | epoch before (zeros for the first) |
| 32 | sign public key of the founder |
| 12 | nonce |
| 1 | number of members m, founder included |
| m × 88 | for each: first 8 bytes of SHA-256 of the member's box public key; a fresh X25519 public key; the new epoch key (32 bytes) sealed: AES-256-GCM, nonce 12 zero bytes, no additional data, key = HKDF-SHA-256 of the X25519 secret, no salt, info `hushmesh key` followed by fresh public key and member's public key, 32 bytes |
| rest | AES-256-GCM of the roster under the new key, with the nonce, additional data = everything before |
| 64 | signature |

Roster: JSON: `g` name of the group, `no` number of the epoch (1, 2, ...), `t` time, `m` list of `[name, sign, box]`, `out` list of names that were removed with this letter, `after` ids.
The **epoch** of the 8 bytes in an envelope: the first 8 bytes of the key letter's id.
