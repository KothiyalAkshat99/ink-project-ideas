# Rules and scoring

Rules are a Sigma-like YAML subset, one file per rule: id, title, logsource (event type), detection (named
selections: field[|contains|startswith|endswith]: value or [values] - all fields of a selection must match, a list
matches any value, comparisons are case-insensitive on the string form) and condition:
`<sel>`, `<sel> and not <sel>`, `<sel> or <sel>`, optionally followed by `| count() by <field> > <n> within <m>m`.
Alerts: without count, every matching event is an alert. With count, per value of the field keep the matching events
of the last <m> minutes (inclusive); when there are more than <n>, raise an alert on that event, covering those
events, and start counting again from empty.
Scoring a world: a scenario step is caught by a rule if one of its alerts covers an event labelled with that step.
Matrix: scenario,step,caught_by (rule ids, space-separated, sorted; empty = missed), one line per step in the order
steps first appear. False positives: alerts covering no labelled event, per day of the alert's event and rule:
date,rule,false_positives (only non-zero).
