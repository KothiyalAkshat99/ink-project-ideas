# Lodge accounts (Pemba, Asoj 2082)

Lodges have many guest devices: an account can now own address ranges. accounts.csv replaces subscribers.csv:
account, name, site, bundle, start_bs, ranges (CIDR list separated by ;). A single address is a /32.
When ranges overlap, the most specific (longest prefix) wins: a /29 inside a lodge's /24 belongs to its own account.
All other rules stay. subscribers.csv files are still read (each subscriber is one /32 account).
