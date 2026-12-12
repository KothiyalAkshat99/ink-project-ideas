# Risk bordereau standard v1 (Kwame's desk, 2025)

Our own field list, one row per certificate transaction. Partners map their columns to these names in a profile.

| Field | Type | Mandatory | Notes |
|---|---|---|---|
| UMR | text | yes | binder unique market reference |
| CertificateRef | text | yes | unique per coverholder and year |
| TransactionType | New / Renewal / MTA / Cancellation | yes | |
| InsuredName | text | yes | a business name |
| RiskPostcodeDistrict | text | no | outward code only (e.g. LS6) |
| RiskCountry | ISO 3166 alpha-2 | yes | |
| ClassOfBusiness | text | yes | |
| InceptionDate | date | yes | |
| ExpiryDate | date | yes | after inception |
| Currency | ISO 4217 | yes | |
| SumInsured | money | no | |
| GrossPremium | money | yes | negative only on Cancellation |
| CommissionPct | percent | yes | e.g. 27.5 |
| Commission | money | no | gross x pct, to the penny |
| NetPremium | money | yes | gross less commission |
| ReportingMonth | yyyy-mm | yes | |
