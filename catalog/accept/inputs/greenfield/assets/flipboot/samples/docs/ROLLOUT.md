# Staged rollout (Youssef, November 2026)

We are at 2,000 units (fleet/units.csv from the fleet server) and a bad release now means two hundred farm visits.
Each release gets a rollout file; `fbroll plan --fleet fleet/units.csv --conf FILE --today YYYY-MM-DD --csv OUT`
says which ring each unit is in. The fleet server pushes ring by ring, a week apart, and stops if the boot logs of a
ring show rollbacks.

    release 2.1.0
    salt WORD                           # changes per release, so the same farms are not always first
    canary UNIT UNIT ...                # may repeat; canary units go first
    exclude board C1                    # FIELD is board or region; matching units get nothing
    exclude region Souss-Massa until 2027-01-20   # excluded while today is before that date
    ring NAME 5%                        # percentages of the eligible units
    ring NAME rest                      # optional; must be last

Eligible = not excluded and not a canary. An excluded unit stays out even if it is listed as a canary. Eligible units
are ordered by the SHA-512 (lowercase hex) of `SALT:UNIT_ID` and cut into rings in order: each percentage ring takes
ceil(eligible * percentage / 100) units (fewer if fewer are left). Units after the last ring are `held`.

Output: `unit_id,ring` for every unit, sorted by unit_id, ring one of `canary`, a ring name, `held`, `excluded`.
It prints the counts in one line: `canary=N RING1=N ... held=N excluded=N`, rings in file order, `held` only when
there are held units. A bad file is refused with `line N: what is wrong` and a non-zero exit, and nothing is written:
rings adding up to more than 100%, a ring after the rest ring, an unknown keyword or field.
