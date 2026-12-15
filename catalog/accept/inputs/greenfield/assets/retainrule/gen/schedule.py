"""retainrule: the agency's schedule revisions and mapping files as data, plus the text Ilse wrote for them.
Shared by gen/retaingen.py (writer + reference model). Stdlib only."""

# class code -> (title, cite, trigger, years or None=permanent, action)
REV1 = {
    "ADM-01": ("Board and committee papers", "1.1", "created", 15, "transfer"),
    "ADM-02": ("General correspondence", "1.4", "created", 5, "destroy"),
    "ADM-03": ("Press cuttings and media monitoring", "1.6", "created", 2, "destroy"),
    "FIN-01": ("Annual accounts and audit certificates", "3.1", "end-of-financial-year", None, "transfer"),
    "FIN-03": ("Payment vouchers and supporting papers", "3.3(a)", "end-of-financial-year", 7, "destroy"),
    "GRT-01": ("Funded grant files", "2.1", "grant-closed", 10, "review"),
    "GRT-02": ("Unsuccessful and withdrawn applications", "2.3", "closed", 5, "destroy"),
    "HR-01": ("Personnel files", "5.1", "closed", 6, "destroy"),
    "HR-02": ("Recruitment files: unsuccessful candidates", "5.4", "closed", 1, "destroy"),
    "PRJ-01": ("Internal project files", "6.2", "closed", 7, "destroy"),
}
REV2 = dict(REV1)
REV2.update({
    "FIN-03": ("Payment vouchers and supporting papers", "3.3(a)", "end-of-financial-year", 6, "destroy"),
    "FIN-04": ("Supplier invoices and credit notes", "3.3(b)", "end-of-financial-year", 6, "destroy"),
    "GRT-03": ("Peer review reports", "2.4", "closed", 5, "destroy"),
    "ADM-04": ("Freedom of information requests", "1.8", "closed", 3, "destroy"),
})
REV3 = dict(REV2)
del REV3["ADM-03"]
REV3.update({
    "ADM-02": ("General correspondence", "1.4", "created", 3, "destroy"),
    "GRT-02": ("Unsuccessful and withdrawn applications", "2.3", "closed", 3, "destroy"),
    "GRT-03": ("Peer review reports", "2.4", "closed", 3, "destroy"),
    "IT-01": ("System and access logs", "7.2", "created", 1, "destroy"),
})
REV4 = dict(REV3)
REV4.update({
    "GRT-02": ("Unsuccessful and withdrawn applications", "2.3", "closed", 2, "destroy"),
    "PRJ-01": ("Internal project files", "6.2", "closed", 6, "destroy"),
    "HR-01": ("Personnel files", "5.1", "closed", 7, "destroy"),
})
REV4_TRANSITIONS = {"GRT-02": "2026-04-01", "PRJ-01": "2026-04-01"}   # triggered before -> keep rev 3 period

REVISIONS = [  # (number, effective, data, title note, file name)
    (1, "2016-07-01", REV1, "first published schedule", "rev1-2016-07-01.rrs"),
    (2, "2020-01-01", REV2, "invoices, peer review and FOI added", "rev2-2020-01-01.rrs"),
    (3, "2025-04-01", REV3, "shorter periods for applications, reviews and correspondence; system logs", "rev3-2025-04-01.rrs"),
    (4, "2026-04-01", REV4, "applications 2y and project files 6y with transition; personnel 7y", "rev4-2026-04-01.rrs"),
]

TRIGGER_NOTES = {
    "created": "the date the record was created",
    "closed": "the date the record was closed (folder closed, case closed, employment ended)",
    "end-of-financial-year": "the first 31 March on or after the record's closing date",
    "grant-closed": "the grant's end date (final report accepted)",
}


def rev_text(num, eff, data, note, prev=None, transitions=None):
    out = [f"# Research funding agency: records retention schedule, revision {num}",
           f"# {note}",
           f'schedule "Records retention schedule"',
           f"revision {num}",
           f"effective {eff}"]
    if prev:
        out.append(f"supersedes {prev}")
    out.append("")
    for code in sorted(data):
        title, cite, trig, years, act = data[code]
        out.append(f'class {code} "{title}"')
        out.append(f'  cite "{cite}"')
        out.append(f"  trigger {trig}")
        out.append("  retain permanent" if years is None else f"  retain {years} years")
        out.append(f"  action {act}")
        if transitions and code in transitions:
            out.append(f"  transition triggered-before {transitions[code]} keep-revision {num - 1}")
        out.append("")
    return "\n".join(out)


BROKEN = """# draft of revision 5 that Ilse's colleague started (do not publish)
schedule "Records retention schedule"
revision 5
effective 2027-04-01
supersedes 4

class ADM-01 "Board and committee papers"
  cite "1.1"
  trigger created
  retain 15 years
  action transfer

class ADM-02 "General correspondence"
  trigger created
  retain 3 years
  action destroy

class FIN-03 "Payment vouchers and supporting papers"
  cite "3.3(a)"
  trigger end-of-financial-year
  retain 6 yrs
  action destroy

class FIN-03 "Payment vouchers (duplicate paste)"
  cite "3.3(a)"
  trigger end-of-financial-year
  retain 6 years
  action destroy

class HR-01 "Personnel files"
  cite "5.1"
  trigger left-agency
  retain 7 years
  action shred
"""
# expected problems (line numbers in BROKEN): 13 class ADM-02 has no cite; 21 bad period "6 yrs";
# 24 duplicate class FIN-03; 32 unknown trigger left-agency; 34 unknown action shred
BROKEN_PROBLEMS = [(13, "ADM-02", "cite"), (21, "FIN-03", "6 yrs"), (24, "FIN-03", "duplicate"),
                   (32, "HR-01", "left-agency"), (34, "HR-01", "shred")]

LANGUAGE = """# Retention schedule files (.rrs): what I want them to look like

Ilse, December 2025. One file per published revision, in schedule/. Plain text, UTF-8, one statement per line,
`#` starts a comment, blank lines are ignored, indentation is for people only.

```
schedule "Records retention schedule"
revision 3
effective 2025-04-01
supersedes 2

class FIN-03 "Payment vouchers and supporting papers"
  cite "3.3(a)"
  trigger end-of-financial-year
  retain 6 years
  action destroy
```

- `revision` is a whole number; `effective` is the first day the revision applies (YYYY-MM-DD); `supersedes`
  names the revision it replaces (absent only for revision 1).
- `class CODE "title"` opens a record class. Codes are letters, digits and hyphens, unique within a revision.
- Every class needs exactly one `cite` (the paragraph of the published schedule, quoted), one `trigger`, one
  `retain` and one `action`.
- Triggers: `created`, `closed`, `end-of-financial-year` (the first 31 March on or after the closing date; our
  financial year ends on 31 March) and `grant-closed` (the grant's end date).
- `retain N years` or `retain N months`, or `retain permanent` (never disposed of; it still has an action, which
  is what happens if the schedule ever changes).
- Actions: `destroy`, `review` (a reviewer decides), `transfer` (to the national archives).
- A record becomes due on the trigger date plus the period (29 February plus whole years lands on 28 February) and
  may be disposed of from that day.

What the published schedule says between revisions: summaries are in schedule/CHANGES.txt.
"""

CHANGES = """Revision history of the agency's records retention schedule (from the published PDF's front page)

Revision 1, effective 1 July 2016: first schedule approved by the Board.
Revision 2, effective 1 January 2020: added supplier invoices (3.3(b)), peer review reports (2.4) and freedom of
  information requests (1.8); payment vouchers reduced from 7 to 6 years after the external auditor's advice.
Revision 3, effective 1 April 2025: press cuttings dropped (now held by the communications team's media service);
  unsuccessful applications and peer review reports down to 3 years; general correspondence down to 3 years;
  system and access logs added (7.2).
"""

FILESHARE_MAP = """# Ilse's mapping of the corporate file share export to schedule classes.
# The share is Windows (NTFS): paths are not case-sensitive. First matching rule wins.
system fileshare
key path
match case-insensitive
date created <- created
date closed <- folder_closed
date grant-closed <- folder_closed

rule path "Board/**"                         -> ADM-01
rule path "Corporate/Correspondence/**"      -> ADM-02
rule path "Corporate/FOI/**"                 -> ADM-04
rule path "Finance/Accounts/*"               -> FIN-01
rule path "Finance/Payments/**"              -> FIN-03
rule path "Finance/Invoices/**"              -> FIN-04
rule path "HR/**/Payroll"                    -> FIN-03
rule path "HR/Personnel/**"                  -> HR-01
rule path "HR/Recruitment/*/Unsuccessful"    -> HR-02
rule path "Grants/*/Awards/*"                -> GRT-01
rule path "Grants/*/Declined/*"              -> GRT-02
rule path "Grants/*/Reviews/*"               -> GRT-03
rule path "IT/Logs/**"                       -> IT-01
rule path "Projects/*"                       -> PRJ-01
"""

CASES_MAP = """# Ilse's mapping of the case-management export (one row per case) to schedule classes.
# Values compare exactly (the case system's codes are upper-case). First matching rule wins.
system cases
key case_id
date created <- opened
date closed <- closed
date grant-closed <- grant_end

rule where case_type = "GRANT" and outcome = "FUNDED"                      -> GRT-01
rule where case_type = "GRANT" and outcome in ("DECLINED", "WITHDRAWN")    -> GRT-02
rule where case_type = "REVIEW"                                          -> GRT-03
rule where case_type = "FOI"                                             -> ADM-04
rule where case_type = "COMPLAINT"                                       -> ADM-02
"""

MAIL_MAP = """# Ilse's mapping of the mail archive's retention tags to schedule classes (agreed with IT, June 2026).
# The archive exports JSON lines, dates as dd/MM/yyyy HH:mm (UK local), and its own litigation-hold flag.
system mailarchive
format jsonl
key archive_id
date-format dd/MM/yyyy HH:mm
date created <- oldest_item
date closed <- mailbox_closed
hold <- litigation_hold

rule where retention_tag = "EXEC-PERM" -> ADM-01
rule where retention_tag = "FIN-6"     -> FIN-03
rule where retention_tag = "GRANTS"    -> GRT-01
rule where retention_tag = "HR-CASE"   -> HR-01
rule where retention_tag = "STD-3"     -> ADM-02
"""
