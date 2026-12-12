# Import file for our tax adviser's software (Kontora OSS module, layout 3)

Our tax adviser (Steuerberatung Lindemann) files the OSS return from this file. Plain text, UTF-8, ';' separated,
decimal comma, no quotes, one record per line:
- H;<company name in capitals>;<VAT id>;<year>;<quarter number>
- L;<country>;<S|R>;<rate>;<taxable>;<vat>         one per return line, in the order of the review CSV
- K;<country>;<year of the corrected period>;<quarter>;<vat correction>   one per correction line
- S;<number of L records>;<number of K records>;<sum of all L vat and K corrections>
Amounts with two decimals. File name OSS_<year>Q<n>_FJELLPFAD.txt. A review CSV (the return lines and corrections)
goes with it.
