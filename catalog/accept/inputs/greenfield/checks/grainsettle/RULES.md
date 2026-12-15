# grainsettle rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dup_row | s1 | Turn 2-4: a ticket exported twice by the scale PC (same elevator and ticket number) is kept once and the duplicate is reported. | s1.duplicate_reported |
| R_tare_gross | s1 | Turn 3-5: a ticket whose tare is not below its gross is refused with its elevator, ticket number or line, never settled as negative grain. | s1.tare_over_gross_refused |
| R_grade | s1 | Turn 3: each ticket gets its US numerical grade from the grade-limit table (worst factor decides; Sample grade when it meets no grade). | s1.planted_grades, s1.register_week |
| R_receipts | s1 | Turn 5: daily receipts as CSV, loads and bushels per day, elevator and crop, to compare with what the elevator managers phone in. | s1.day_receipts |
| R_dockage_half | s2 | Turn 4: wheat dockage is taken in whole and half percent; fractions below a half are dropped (1.4 % -> 1.0 %). | s2.july_wheat_dockage, s2.below_floor_two_rates |
| R_tw_fraction | s2 | Turn 1-3: test-weight discounts count every started step below base (53.5 is one step, 53.4 two), with the deeper rate below the floor. | s2.worksheet_week, s2.one_step_each |
| R_sched_check | s2 | Turn 3-5: an unknown key or a missing value in a schedule file is refused naming the key and the commodity section. | s2.schedule_typo_named |
| R_latest_regrade | s3 | Turn 2-4: corrections apply in date order; a later re-grade replaces only the values it carries (the auditor's rule). | s3.regrade_twice_latest |
| R_corr_listing | s3 | Turn 5: the auditor's listing of every corrected ticket with dry bushels before and after. | s3.corrections_listing |
| R_corr_unknown | s3 | Turn 4-6: a correction for a ticket that does not exist is reported with its ticket number, not silently dropped. | s3.unknown_ticket_reported |
| R_other_corrections | s3 | Turn 3: re-tares, voids and re-issues count as well; the original ticket stays on file. | s3.retare_void_reissue, s3.worksheet_corrected |
| R_split_round | s4 | Turn 2-4: crop-share loads split by the farm's landlord percent: landlord's bushels and charges rounded to the cent, the operator gets the remainder. | s4.settle_week_fifo, s4.split_load |
| R_basis_unpriced | s4 | Turn 3-5: bushels applied to a basis contract with no futures price yet are listed with no price or amount and paid when priced. | s4.basis_unpriced |
| R_best_price | s4 | Turn 4-6 (merchandiser's request): an option to apply a member's loads to his highest-priced open contract first instead of the oldest. | s4.best_price_option |
| R_contract_check | s4 | Turn 4-6: a contract for a member number that does not exist is refused with the contract and member named. | s4.contract_unknown_member |
| R_overdraw | s5 | Turn 3-5: a pricing request for more bushels than the member has open is refused naming the member and the bushels available. | s5.overdraw_refused |
| R_accrual_report | s5 | Turn 4: an accrual report of storage and delayed-price charges on the lots still open on a date. | s5.accrual_storage, s5.accrual_dp |
| R_storage | s5 | Turn 2: open storage (S) loads are lots too, with storage charged per the schedule after its free date. | s5.priced_storage |
| R_cy_missing | s6 | Turn 2-4: a ticket whose crop year has no schedule loaded is refused naming the crop year, never settled on another year's schedule. | s6.missing_crop_year |
| R_reprint | s6 | Turn 4: statements are stored when issued and reprint byte for byte the same later. | s6.reprint_same |
| R_gl | s6 | Turn 3: a GL export of the settlements by the accountant's map (coop/accounting/gl_map.txt). | s6.gl_export |
| R_instr_unknown | s7 | Turn 3-5: an instruction naming a contract that is not the member's (or does not exist) is reported and the rest of the member's order still used. | s7.bad_instruction |
| R_instructions | s7 | Turn 2: members' signed instructions (coop/apply-instructions.csv) set the order of contracts, then oldest-first. | s7.settle_with_instructions, s7.member_order |
| R_lien_payee | s8 | Turn 2: the checks: a member with a lien on the settled crop is paid by check made out to the member and the lender, never by ACH; a payment listing and a check register. | s8.payment_summary, s8.check_register |
| R_bad_routing | s8 | Turn 3-5: a routing number that fails the ABA check digit is reported and that member paid by check. | s8.bad_routing |
| R_nacha_blocks | s8 | Turn 2-5: the ACH file is padded with 9-records to a multiple of ten lines (blocking factor 10). | s8.ach_blocked |
| R_storage_keys | s9 | Turn 3-5: a schedule that still has storage_* lines is accepted with a warning naming them (storage is no longer charged). | s9.storage_keys_warned |
| R_conversion | s9 | Turn 2: open storage lots became delayed price on 1 September with the office's final storage amounts; the September requests are priced. | s9.converted_lots_priced |
| R_adjustments | s10 | Turn 2: the old program's manual adjustment (AJ) records are listed with member, amount and memo, not matched to tickets. | s10.adjustments_listed |
| R_recon_speed | s10 | Turn 4-5: the whole season (about 9,700 tickets) reconciles in under a minute. | s10.season_fast |
