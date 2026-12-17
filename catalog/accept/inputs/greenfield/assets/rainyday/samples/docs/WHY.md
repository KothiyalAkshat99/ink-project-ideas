# Why

`rainyday why FILE:IDEA [--world W]`

    no-job-and-rent is short in 2027-09 by 212.000,00 pesos
    because of these together:
      drop flor from 2027-05  (no-job)
      change rent 820.000 pesos from 2027-04  (no-job-and-rent)
    without them the lowest month is 2027-07 with 88.000,00 pesos

First line: the first month that ends below zero and by how much.

**Because of** is the smallest set of changes (`add`, `drop`, `change`, `set`; those of the idea and of all it starts from, not the wishes) without which no month is short, while everything else in the idea stays. If several sets are equally small: compare them change by change in the order of the file, the older idea's
changes first; the set whose changes come earlier wins. One change alone: `because of:`. A change of something that is no longer there because its `add` was left out, or a `drop` of it, does nothing.

Last line: the idea without these changes, its lowest month (the earliest). With one change `without it`.

Never short: `no-job is never short`. If no set helps, the second and last line is `not because of a change: the plan itself is short in 2027-08` (the first short month of `base`).
