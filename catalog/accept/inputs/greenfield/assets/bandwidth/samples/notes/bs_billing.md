# Billing months (Pemba, August 2025)

The cooperative bills by Bikram Sambat months, from Nepal-time midnight of the 1st to the end of the last day.
Month lengths change every year (29-32 days) and cannot be computed: use the table bs_months_2080_2085.csv (from
the nepali-datetime project, Apache-2.0); BS 2082-01-01 is 14 April 2025. Refuse any date outside BS 2080-2085
with a clear message (do not guess).

Bill per account and BS month:
- active days: the whole month, or from start_bs to the month's end when the connection started in that month;
- fee = monthly fee x active days / days in that month, rounded down to the paisa;
- day usage above the quota: overage = ceil(overage bytes x rate per GB / 10^9) paisa;
- rollover (board decision, Ashar 2082): unused day quota of the previous month carries over, at most half a
  quota: quota this month = quota + min(quota / 2, max(0, last month's quota - last month's day usage)), when the
  account had a bill last month (last month's own rollover does not carry again);
- columns: account, bs_month (yyyy-mm), active_days, day_bytes, night_bytes, quota_bytes, overage_bytes, fee_npr,
  overage_npr, total_npr.
