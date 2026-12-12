# Retention schedule files (.rrs): what I want them to look like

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
