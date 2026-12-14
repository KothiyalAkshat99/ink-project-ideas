# Export for the accountant (Pemba, Mangsir 2082)

The cooperative's accountant (in Salleri) imports one line per bill: BS date of the month's last day as yyyy/mm/dd,
account, account name, total in NPR written the Nepali way: lakh grouping (12,34,567.50) and two decimals.
Semicolon separated, UTF-8, header: miti;khata;naam;rakam
Bills in account order, then one last line with khata JAMMA, naam Jamma and the sum of all the month's bills.
