# Subscribers, bundles and usage (Pemba, July 2025)

subscribers.csv: account, name, ip, site, bundle, start_bs (BS date yyyy-mm-dd the connection started).
sites.csv: site, name, exporter (the village router's address).
bundles.csv: bundle, day_quota_gb, monthly_fee_npr, overage_npr_per_gb.

Counting
- A flow counts for a subscriber when the subscriber's IP is its source or destination AND the flow was exported by
  the router of the subscriber's own site (the Lukla core router also exports flows; never count those).
- Traffic between two of our own addresses (both in 10.0.0.0/8) is free: count it for nobody.
- Time is Nepal time (UTC+05:45). A flow belongs to the date and time of its end.
- Night window 23:00-06:00 (end time >= 23:00 or < 06:00) is free; the rest is day usage. GB = 10^9 bytes.

Daily report: per account and date: day bytes, night bytes (accounts with no traffic that day are left out).
