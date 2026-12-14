# Two hospitals, one register

Version 10, November 2026.

`locations.csv` may have a fourth column, `site`. Without it everything is one site. Each site has exactly one
location of kind `pharmacy`. ISSUE and RETURN go to and from the pharmacy of the ward's own site.

New kind `TRANSFER`, pharmacy to pharmacy: `location` is the receiving pharmacy, `ref` is `from:<code>` naming the
sending pharmacy (`E_SYNTAX` if `ref` is not of that form; `E_PRODUCT` if either is not a pharmacy or they are the
same). - qty at the sender, + qty at the receiver. `by` PHARM; witness required, PHARM or PTECH (the person receiving).

`cdl balance` and `cdl totals` take `--site S` to keep only rows whose location is on site S. Without it, and on
registers whose locations have no site column, output is exactly as before.
