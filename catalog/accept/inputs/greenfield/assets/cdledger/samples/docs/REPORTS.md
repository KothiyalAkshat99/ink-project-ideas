# Reports

Version 1, March 2026.

Numbers in every report are plain decimals: no exponent, no thousands separator, no trailing zeros after the point
and no lone point (`12.5`, `120`, `0.25`, `0`), with `-` for negatives. CSV files use `\n` line ends and RFC 4180 quoting
where needed. All balances must be exact: never round.

## cdl balance --reg REG --csv OUT

```
location,product,unit,balance
```

One row for every (location, product) pair that has a balance (RULES.md), sorted by location code then product code
(plain byte order).

## cdl checks --reg REG --csv OUT

```
seq,location,product,balance,counted,difference
```

One row per CHECK entry in register order: the balance at that point of the register (after everything before it),
the counted quantity, and counted minus balance. Prints `checks=N discrepancies=D` on stdout, D counting the rows
whose difference is not 0.
