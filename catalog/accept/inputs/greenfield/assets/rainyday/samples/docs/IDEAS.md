# Ideas

A file of ideas sits next to the plan. The plan itself is the idea called `base`.

    plan casa.plan
    idea rent-jumps
      change rent 820.000 pesos from 2027-04
    idea no-job
      drop flor from 2027-05
      add once 2027-05 earn severance 4.200.000 pesos
    idea no-job-no-car from no-job
      drop bus-and-fuel from 2027-06

An idea starts from `base`, or from another idea further up in the file, and changes it. The changes happen in the order of the file, the older idea's first:

- `add LINE` with any earn, spend or once line. The name must be new.
- `drop NAME` or `drop NAME from M`: from month M on it does not happen any more.
- `change NAME AMOUNT pesos` or `... from M`: another amount; with `from M` the old one holds until the month before, and whatever earlier changes said about M or later is replaced. It stays in the same calendar months, follows prices the same way; the new amount is
  the amount in month M (without `from M`, it takes the place of the number in the plan).
- `set prices P%` or `set prices P% from M`: the same for inflation.

A name that is not there, an idea from nowhere, a change nobody understands: file, line, exit 1.

`rainyday ideas FILE` prints one line per idea, `base` first, every idea under the one it starts from, two spaces deeper, in the order of the file:

    base | lowest 212.400,00 in 2027-07 | end 1.234.000,00 | never short
      rent-jumps | lowest -96.000,00 in 2027-07 | end 12.000,00 | short in 2027-06
      no-job | ...
        no-job-no-car | ...

`short in` is the first month that ends below zero. `run` takes `FILE` or `FILE:IDEA` in place of the plan.
