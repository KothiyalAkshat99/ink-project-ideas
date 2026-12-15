# Signatures and checkpoints

Version 2, March 2026.

## What the tablets sign

Every ward tablet and pharmacy terminal signs each entry with the badge key of the person making it (`sig_by`) and of
the witness (`sig_wit`). The signed message (the "statement") is the UTF-8 bytes of the ten fields `kind` to `note`,
each escaped as in REGISTER.md, joined with `|`:

```
kind|location|product|qty|when|by|witness|patient|ref|note
```

Signatures are ECDSA on P-256 with SHA-256, 64 bytes (r then s, 32 bytes each, big-endian; the IEEE P1363 form),
written as standard base64 with padding. Public keys are `keys/<staff id>.pub`, SubjectPublicKeyInfo PEM. .NET's own
`ECDsa` reads both; nothing else is needed.

- `sig_by` must be a valid signature by `by`.
- With a witness, `sig_wit` must be a valid signature by the witness; without one it must be empty.
- Agency nurses (role `AGY`, from the March staff export) have no badge key. The tablet checks their PIN against the
  agency booking and puts the literal text `PIN` in `sig_wit`. `PIN` is accepted only when the witness's role is AGY.
  AGY nurses may witness ADMIN and CHECK (and WASTE once liquids come); they never make entries.

Append refuses a line whose signatures fail with `E_SIG`, checked after `E_ROLE` and before `E_STOCK`.

## Checkpoints

After the entries of each batch, append adds one more record: a checkpoint. Its `kind` is `CHECKPOINT`, `by` is
`REGISTER`, `sig_by` is the register host's signature (key `register-key.pem` in REG, PKCS#8 PEM; public half
`keys/register.pub`) over the UTF-8 bytes of

```
CHECKPOINT|<its seq>|<its prev>
```

`batch` is the batch's id, `at` the batch's `at`; every other field is empty. The checkpoint seals everything before
it, because `prev` is the hash of the record before it. `appended N entries seq A-B` still counts entries only.
Registers written before checkpoints existed stay valid as they are.

## verify, version 2

The OK line counts checkpoints in `checkpoints=C`. After `HASH`, three more checks:

5. `KEY`: an entry's `by` is empty, or `by`/`witness` is not in staff.csv, is not in post on the date of `when`, or
   has no key file (a PIN witness needs none); a checkpoint whose `by` is not `REGISTER`.
6. `SIG_BY`: the `sig_by` signature does not verify (for a checkpoint: with keys/register.pub over its message).
7. `SIG_WIT`: the witness signature does not verify, `PIN` for a witness who is not AGY, or a `sig_wit` with no
   witness (on a checkpoint `sig_wit` must be empty).

`training/` holds four training staff with their private keys, for tests only; they are not in any live staff export.
