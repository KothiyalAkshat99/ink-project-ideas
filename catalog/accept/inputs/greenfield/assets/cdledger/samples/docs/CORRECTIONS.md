# Corrections, late entries, register pages and shift reports

Version 4, May 2026 (after the inspection).

## Corrections by dated note

Nothing in the register is ever changed. A mistake is corrected by a new entry of kind `CORRECT`:

- `ref` is `seq:N`, N being an entry already in the register (in an earlier batch) of kind RECEIVE, ISSUE, ADMIN,
  WASTE, RETURN or DESTROY; `location` and `product` are that entry's.
- `qty` is what the entry should have said (it may be 0, e.g. a dose recorded and then withheld). Same unit rules.
- `note` is the reason and is required (`E_SYNTAX` without one); `by` PHARM, RN or RM; witness required: PHARM,
  PTECH, RN, RM or ODP.
- Effect: at the correction's own place in the register, every balance the corrected entry changed moves by the
  difference between what the entry should have done and what it currently does (the original, or the latest
  correction of it if there is one). The running balances shown for earlier lines never change.

A bad reference (no such entry yet, a later one, a CHECK or another CORRECT, a different location or product) is
`E_REF`.

## On the day

Reg 19 asks for entries on the day, or the next day if that is not reasonably practicable. An entry whose `when` is
on a UK date earlier than the day before the append's UK date, or whose `when` is later than the moment of the append,
is refused with `E_LATE`. Every kind, corrections included.

The order of refusal codes is now: E_SYNTAX, E_PRODUCT, E_UNITS, E_WITNESS, E_STAFF, E_ROLE, E_SIG, E_REF, E_LATE,
E_STOCK.

## cdl page --reg REG --location L --product P --csv OUT

The register page for one product at one location, in register order:

```
seq,when,kind,in,out,balance,counted,by,witness,patient,ref,note
```

Rows: every entry that changes this balance, every CHECK of P at L, every CORRECT of P at L (and every CORRECT that
changes this balance). `when` is printed as UK local time with its offset: `2026-05-04T21:36+01:00`. `in`/`out`: how
much this row added or took (for a CORRECT, the difference; both empty when nothing changed, and on a CHECK).
`balance`: after the row. `counted`: the CHECK's count, empty otherwise. `note` as written (unescaped).

## cdl shift --reg REG --location L --date D --shift day|night --csv OUT

The handover report. The day shift runs 08:00 to 20:00 UK local time on D, the night shift 20:00 on D to 08:00 on the
next day. Rows: the rows of all of L's pages whose `when` falls in the shift (start included, end not), in register
order:

```
seq,when,kind,product,in,out,balance,by,witness
```

`balance` is that product's balance at L after the row (in register order, whatever the `when`). Prints
`shift L D night hours=H entries=N` on stdout, H being the real length of the shift in hours.
