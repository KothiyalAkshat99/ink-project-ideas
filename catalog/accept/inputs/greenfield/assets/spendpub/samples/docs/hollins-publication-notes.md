# Hollins Vale District Council: spending over £500 (about this data)

Published monthly under the Local Government Transparency Code. One CSV per month, UTF-8, comma-separated, header row:

| Column | Content |
|---|---|
| Body Name | Hollins Vale District Council |
| Body | E07000999 (our organisation code in the published files) |
| Date | payment date, dd/mm/yyyy |
| Transaction Number | the ledger's transaction reference |
| Net Amount | amount excluding recoverable VAT, two decimals, negative for credits |
| Supplier Name | the supplier's name from our records; personal data replaced by `REDACTED - PERSONAL DATA` |
| Supplier ID | our supplier number; blank when the name is redacted |
| Expense Area | cost centre name |
| Expense Type | subjective (account) name |
| Expense Code | subjective code |

Included: payments whose net amount is over £500 (a payment of exactly £500.00 is not included), and credits whose
net amount is over £500 in absolute value. File name `hollins-spend-YYYY-MM.csv`.
