Lenning Water Watch -- programme rules (Rhiannon, for whoever runs the numbers)

Sites and reaches: plan/sites.csv, plan/reaches.geojson (WGS84). Fortnightly sites are sampled in every window,
monthly sites in W01, W03 and W05 only. Retired and proposed sites are not in the plan.
Windows: plan/windows_2026Q1.csv, start and end dates inclusive. The DATE SAMPLED field counts, not created_at.
Volunteers type the site code (s14, S14 and S014 are the same site).
Coverage = planned site-windows with at least one counted sample / planned site-windows. Two samples at one site
in one window count once.
Calibration: a sample counts only if the volunteer's HI713 checker had an in-spec CAL Check on the sample day or
in the 30 days before (logbook/calibration_log.xlsx). Serials are 713-NNNNN; people type them with spaces or no dash.
Location: a sample more than 100 m from its site, or within 50 m of a different reach (and not its own), is flagged
for correction. Never move or drop it. A point more than 20 km from every reach (phones that swap lat and lon)
is flagged invalid-location only; a sample without a fix is flagged no-location.
Consent: names are published only for volunteers whose returned form says Yes (consent_register.csv, matched on
the Epicollect login email). Everyone else appears as their volunteer code.
Downloads: each Epicollect download holds everything on the server at that moment. If the same ec5_uuid is in
several downloads the one with the latest uploaded_at is the current version; a uuid missing from the newest
download was deleted on the server. A phone that was offline sometimes sends the same sample twice (same
login, site, date and readings within the hour, new uuid): it is one sample.
Archive (partnership, 2023-2025): same rules; monthly sites are sampled in odd-numbered windows.
