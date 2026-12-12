# How we compute the OSS return (finance procedure, Henrik's notes)

- Only sales shipped to other EU countries are in the OSS return (the exports contain only those).
- Rate per line: the rule file's rate for the destination country and the category's rate type, in force on the
  order date. VAT per line = gross * rate / (100 + rate), rounded half up to cents in the order currency; taxable =
  gross - VAT.
- Return lines per country, rate type and rate: sums of taxable and VAT in the order currency, converted to euro at
  the ECB reference rate of the last day of the quarter (if the ECB published nothing that day, the next published
  rate), rounded to cents. File fx/ecb-reference-rates.csv: units of currency per euro.
- Output: country,rate_type,rate,taxable_eur,vat_eur (rate as in the rule file, amounts with two decimals).
- A refund in the same quarter as its order reduces that line's gross before the computation. A refund for an
  order of an earlier quarter that has been filed is a correction to that quarter (see corrections).
