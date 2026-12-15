# Marshby District Council: payments to suppliers over £500 (about this data)

Monthly CSV, UTF-8, comma-separated, header row:

| Column | Content |
|---|---|
| Organisation | Marshby District Council |
| Payment Date | yyyy-mm-dd |
| Reference | the ledger's document number |
| Amount excl VAT | two decimals |
| VAT | two decimals |
| Amount incl VAT | two decimals |
| Supplier | supplier name; personal data shown as `Redacted personal data` |
| Supplier Reference | our vendor number; blank when redacted |
| Service Area | the ledger's service |
| Expenditure Category | the ledger's category |

Marshby applies the £500 threshold to the amount including VAT (over £500; exactly £500.00 is not included).
File name `marshby-spend-YYYY-MM.csv`.
