# Corrections to filed quarters

A refund (or credit note) dated in a later quarter for an order of a filed quarter is a correction of that quarter.
It is declared in the return of the quarter in which it happens, in the corrections section: one line per member
state and original period with the VAT change in euro (negative for refunds) - VAT of the refunded gross at the rate
applied in the original return, converted at the ECB rate used for that original quarter, rounded to cents per
country and period. Output: country,period,vat_correction_eur. Filed returns never change.
A correction register keeps each correction with its source (refund ids), the return that declares it and its status
(open / declared).
