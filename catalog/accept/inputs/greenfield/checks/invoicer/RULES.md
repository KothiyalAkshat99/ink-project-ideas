# invoicer rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_quarter_up | s2 | each time-log entry is rounded up to the next quarter hour (her rule) | s2.report_mehmet_jan, s2.feb_not_double_counted, s2.intern_not_billed |
| R_phase_budget | s2 | an hours budget per HOAI phase with a warning when a phase passes 90 % | s2.budget_warning, s2.no_warning_at_88 |
| R_phase_groups | s3 | lines grouped by HOAI phase with a subtotal each, and a one-page summary in front | s3.group_subtotals, s3.summary_page |
| R_xml_terms | s5 | the XML also carries the payment terms, due date, her payment details and the service period | s5.service_period, s5.payment_means |
| R_check_command | s5 | an `invoicer check` command that runs the same rules on any of her XML files | s5.check_bad_xml, s5.check_new_doc_clean |
| R_profiles | s6 | the city's documents use the XRECHNUNG profile inside the PDF, everyone else EN 16931 | s6.city_profile |
| R_quarter_folder | s6 | a quarterly folder for the Steuerberater with all hybrid PDFs and a SHA-256 manifest | s6.quarter_folder |
| R_open_items | s7 | an open-items list as of a date with aging buckets 0–30, 31–60, 61–90, over 90 days | s7.open_items_may |
| R_eur_equivalent | s8 | the EUR equivalent at the rate valid on the issue date from the dated rate table | s8.eur_equivalent_rate_day, s8.eur_equivalent_day_before, s8.no_rate_refused |
| R_zm | s8 | the quarterly EU sales list (ZM): per EU VAT id the sum of reverse-charge nets | s8.zm_q2 |
| R_vat_return | s9 | the monthly VAT return figures (Kz 81/86 bases and tax, Kz 21, Kz 45) | s9.vat_return_july |
| R_find | s9 | a search over the archive by client, amount range and text | s9.find_exact_amount, s9.find_text, s9.find_client_range |
| R_incoming_export | s10 | incoming invoices go into the quarterly booking export as expenses with input VAT | s10.booking_export_incoming |
| R_hours_form | s10 | Mehmet types his hours into a small form in the terminal instead of the CSV | s10.hours_form, s10.hours_form_invalid |

Specs per session: s1 9, s2 6, s3 5, s4 7, s5 7, s6 6, s7 8, s8 7, s9 8, s10 8 (total 71).
