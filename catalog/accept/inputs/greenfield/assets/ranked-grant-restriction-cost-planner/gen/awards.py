"""Award terms (YAML text, hand-authored look) and the chart of accounts. Imported by build_all.py."""

ACCOUNTS = {
    "6100": ("Salaries - Programme staff", "personnel"), "6110": ("Salaries - Field staff", "personnel"),
    "6120": ("Payroll on-costs (NSSF, SHIF, pension)", "fringe"), "6150": ("Staff welfare", "welfare"),
    "6200": ("Travel - local", "travel"), "6210": ("Per diem and accommodation", "travel"),
    "6300": ("Medical supplies", "supplies"), "6310": ("Laboratory consumables", "supplies"), "6320": ("Office supplies", "supplies"),
    "6400": ("Rent - Kisumu office", "occupancy"), "6410": ("Utilities", "occupancy"),
    "6500": ("Vehicle lease", "vehicle"), "6510": ("Fuel and maintenance", "vehicle"),
    "6600": ("Equipment (non-capitalised)", "equipment"), "6800": ("Bank charges", "bank"), "6900": ("Meetings and entertainment", "entertainment"),
}

MAL = """# Award terms transcribed from the signed grant agreement (Schedule B), checked by Grace 2025-07-04.
award_id: KF-MAL-2025-014
funder: Kestrel Foundation
title: Community malaria case management, Kisumu and Siaya counties
currency: USD
period:
  start: 2025-07-01
  end: 2027-06-30
clauses:
  C3.1: Costs are allowable only if incurred within the award period.
  C4.2: Allowable categories are personnel, fringe, travel, supplies, vehicle, occupancy and equipment; staff welfare, entertainment and bank charges are not allowable.
  C6.1: Indirect costs at 10% of modified total direct costs (MTDC), which exclude equipment.
  C7.3: Any single charge above USD 5,000.00 requires written approval by the grantee's finance director.
budget_lines:
  - {line: PER, name: Personnel, category: personnel, accounts: ["6100", "6110"], budget: 240000.00}
  - {line: FRG, name: Fringe benefits, category: fringe, accounts: ["6120"], budget: 36000.00}
  - {line: TRV, name: Travel, category: travel, accounts: ["6200", "6210"], budget: 28000.00}
  - {line: SUP, name: Supplies, category: supplies, accounts: ["6300", "6310", "6320"], budget: 64000.00}
  - {line: VEH, name: Vehicle, category: vehicle, accounts: ["6500", "6510"], budget: 30000.00}
  - {line: OCC, name: Occupancy, category: occupancy, accounts: ["6400", "6410"], budget: 18000.00}
  - {line: EQP, name: Equipment, category: equipment, accounts: ["6600"], budget: 15000.00}
  - {line: IDC, name: Indirect costs, category: indirect, accounts: [], budget: 41600.00}
indirect:
  rate: 0.10
  base: MTDC
  exclude_categories: [equipment]
  clause: C6.1
approval:
  threshold: 5000.00
  clause: C7.3
allowable_clause: C4.2
period_clause: C3.1
"""

TB = """# Award terms from the Harbourline Trust agreement HT/2024/07, Annex 2 (budget) and Annex 3 (cost rules).
award_id: HT-TB-2024-007
funder: Harbourline Trust
title: TB contact tracing and sputum transport, Homa Bay
currency: USD
period:
  start: 2024-09-01
  end: 2026-08-31
clauses:
  A3.2: Expenditure dated after the end date is not eligible, whatever the invoice or payment date.
  A3.4: Eligible categories are personnel, fringe, travel, supplies and vehicle only.
  A3.7: Indirect costs at 8% of total direct costs.
  A3.9: Charges above USD 5,000.00 need the finance director's approval before reporting.
budget_lines:
  - {line: PER, name: Staff, category: personnel, accounts: ["6100", "6110"], budget: 148000.00}
  - {line: FRG, name: Staff on-costs, category: fringe, accounts: ["6120"], budget: 22200.00}
  - {line: TRV, name: Travel and per diem, category: travel, accounts: ["6200", "6210"], budget: 19500.00}
  - {line: SUP, name: Laboratory and medical supplies, category: supplies, accounts: ["6300", "6310", "6320"], budget: 41000.00}
  - {line: VEH, name: Transport, category: vehicle, accounts: ["6500", "6510"], budget: 21000.00}
  - {line: IDC, name: Indirect, category: indirect, accounts: [], budget: 20136.00}
indirect:
  rate: 0.08
  base: TDC
  exclude_categories: []
  clause: A3.7
approval:
  threshold: 5000.00
  clause: A3.9
allowable_clause: A3.4
period_clause: A3.2
"""

WASH = """# Amaranth Fund award letter AF-WASH-2026-002 (signed 2026-06-12); cost policy v3.
award_id: AF-WASH-2026-002
funder: Amaranth Fund
title: Water point rehabilitation and hygiene promotion, Siaya
currency: USD
period:
  start: 2026-07-01
  end: 2028-06-30
clauses:
  P2.1: Only costs incurred within the grant period may be charged.
  P2.3: Allowable categories are personnel, travel, supplies and occupancy.
  P2.6: Indirect costs at 7% of salaries and wages only.
  P2.8: Individual charges above USD 2,500.00 require finance director sign-off.
budget_lines:
  - {line: PER, name: Salaries and wages, category: personnel, accounts: ["6100", "6110"], budget: 96000.00}
  - {line: TRV, name: Travel, category: travel, accounts: ["6200", "6210"], budget: 18000.00}
  - {line: SUP, name: Supplies and materials, category: supplies, accounts: ["6300", "6310", "6320"], budget: 52000.00}
  - {line: OCC, name: Office costs, category: occupancy, accounts: ["6400", "6410"], budget: 9600.00}
  - {line: IDC, name: Indirect costs, category: indirect, accounts: [], budget: 6720.00}
indirect:
  rate: 0.07
  base: SALARIES
  exclude_categories: [travel, supplies, occupancy]
  clause: P2.6
approval:
  threshold: 2500.00
  clause: P2.8
allowable_clause: P2.3
period_clause: P2.1
"""
