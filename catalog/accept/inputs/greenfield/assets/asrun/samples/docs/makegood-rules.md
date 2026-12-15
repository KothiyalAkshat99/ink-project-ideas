# Make-good rules (sales, March 2026)

For each missed spot, in order of its scheduled time: the first break after it, on the same channel within 7 days,
in the same daypart, with enough unsold seconds (Capacity_s - Booked_s in the avails export, counting make-goods
already proposed), with no spot of the same product category, no spot of the same advertiser and no spot of a
competitor (sales/competitors.csv) in it. If none, the proposal says "no slot".
Proposals CSV: proposal_id,missed_day,event_no,house_id,advertiser,product,duration_s,daypart,proposed_day,
proposed_break,proposed_start,programme. proposal_id is MG<MMDD of the missed day>-<running number over the whole run, 3 digits>.
