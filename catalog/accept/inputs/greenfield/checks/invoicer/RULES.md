# invoicer rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_due_date | s1 | Turn 4: each invoice prints a due date from the client's payment terms; a Zahlungsziel in the invoice file wins. | s1.due_dates, s1.due_date_30_day_client |
| R_year_list | s1 | Turn 6: invoicer list --year shows the issued invoices in number order with net, VAT and gross and a year total; a failed issue burns no number. | s1.numbering_and_year_list, s1.unknown_client_burns_no_number |
| R_quarter_up | s2 | Turn 7: a monthly hours report per person and project as CSV, each time-log entry rounded up to the next quarter hour (her rule); internal hours listed, not billed | s2.report_mehmet_jan, s2.feb_not_double_counted, s2.intern_not_billed |
| R_phase_budget | s2 | Turn 5: an hours budget per HOAI phase with a warning when a phase passes 90 % | s2.budget_warning, s2.no_warning_at_88 |
| R_phase_groups | s3 | lines grouped by HOAI phase with a subtotal each, and a one-page summary in front | s3.group_subtotals, s3.summary_page |
| R_partial_correction | s4 | Turn 6: a partial correction document for an invoice where only one line was wrong: the difference only, referring to the original. | s4.partial_correction |
| R_project_statement | s4 | Turn 8: a billing statement per project: agreed fee, invoiced so far, cancelled, remaining. | s4.project_statement |
| R_storno | s4 | Turn 3: a Storno for a wrong invoice: its own number, the amounts mirrored, a reference to the original, which stays in the year list. | s4.storno_new_number, s4.issued_stays_in_list |
| R_xml_terms | s5 | the XML also carries the payment terms, due date, her payment details and the service period | s5.service_period, s5.payment_means |
| R_check_command | s5 | an `invoicer check` command that runs the same rules on any of her XML files | s5.check_bad_xml, s5.check_new_doc_clean |
| R_profiles | s6 | Turn 4: the city's documents use the XRECHNUNG profile inside the PDF, everyone else EN 16931 | s6.city_profile |
| R_quarter_folder | s6 | Turn 6: a quarterly folder for the Steuerberater with all hybrid PDFs and a SHA-256 manifest | s6.quarter_folder |
| R_open_items | s7 | Turn 7: an open-items list as of a date with aging buckets 0–30, 31–60, 61–90, over 90 days | s7.open_items_may, s7.split_transfer |
| R_reminders | s7 | Turn 4: a polite reminder for late invoices with the legal late-payment interest for business clients, one row per rate period, and the flat fee. | s7.interest_2026_019 |
| R_review | s7 | Turn 3: the uncertain payments are answered yes or no in the terminal or from a script, and the answer is kept when the export is read again. | s7.decision_sticks, s7.interactive_review |
| R_eur_equivalent | s8 | Turn 5: the EUR equivalent at the rate valid on the issue date from the dated rate table | s8.eur_equivalent_rate_day, s8.eur_equivalent_day_before, s8.no_rate_refused |
| R_zm | s8 | Turn 6: the quarterly EU sales list (ZM): per EU VAT id the sum of reverse-charge nets | s8.zm_q2 |
| R_vat_id | s8 | Turn 3: reverse charge for the Rotterdam firm, and a customer's VAT ID is checked by country when the client is added. | s8.malformed_vat_id |
| R_q2_takeover | s8 | Turn 6: the Q2 documents issued on the old laptop are taken over like the March-May ones, the Rotterdam reverse-charge ones included. | s8.reverse_charge_xml |
| R_vat_return | s9 | Turn 8: the monthly VAT return figures (Kz 81/86 bases and tax, Kz 21, Kz 45) | s9.vat_return_july |
| R_find | s9 | Turn 9: a search over the archive by client, amount range and text | s9.find_exact_amount, s9.find_text, s9.find_client_range |
| R_year_close | s9 | Turn 2: a year close that checks the numbering has no gaps and reports a missing number without renumbering; and the quarterly booking CSV in DATEV style. | s9.gap_reported |
| R_incoming_export | s10 | Turn 8: incoming invoices go into the quarterly booking export as expenses with input VAT | s10.booking_export_incoming |
| R_hours_form | s10 | Turn 6: Mehmet types his hours into a small form in the terminal instead of the CSV | s10.hours_form, s10.hours_form_invalid |
| R_quotes_removed | s10 | Turn 5: the quotes (Angebote) feature was never used and goes; the old command says it was removed. | s10.quotes_removed |
| R_sums_check | s10 | Turn 3: incoming invoices are checked with the city's rules; one whose sums don't add up is flagged with the rule and left out of what she owes. | s10.bad_invoice_flagged |
| R_duplicate_invoice | s10 | Turn 4: the same incoming invoice under another file name is flagged and counted once; the total is what she really owes. | s10.payables_total, s10.duplicate_flagged |

Specs per session: s1 9, s2 6, s3 5, s4 7, s5 7, s6 6, s7 8, s8 7, s9 8, s10 8 (total 71).
