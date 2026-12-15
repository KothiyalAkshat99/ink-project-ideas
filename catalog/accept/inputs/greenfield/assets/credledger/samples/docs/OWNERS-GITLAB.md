# Owners for Bassin Labs (Montréal) repositories — GitLab CODEOWNERS

Bassin's 4 repositories (mirrors-mtl/) come from their GitLab. Their CODEOWNERS uses GitLab's syntax; ours stays as
docs/OWNERS.md says. A mirror ingested or scanned with `--org mtl` uses these rules:

- Which file: the first that exists at HEAD of `CODEOWNERS`, `docs/CODEOWNERS`, `.gitlab/CODEOWNERS`.
- Patterns, comments and the "last match wins" rule are the same as docs/OWNERS.md, but **per section**.
- A section starts with a line `[Name]`, optionally `^[Name]` (optional section) and/or an approvals count
  `[Name][2]`, optionally followed by default owners: `[Documentation] @bassin/redaction`. Lines before the first
  section are in an unnamed section. Section names are compared without regard to case; a name used twice is one
  section (its entries in file order).
- In a section, an entry with no owners takes the section's default owners (none if the section has none).
- A path's owners are the union, over all sections, of the owners of the last entry in that section that matches it.
- Owners may be nested groups: `@bassin/facturation/backend`.

Repository names: a repository from org `mtl` is called `mtl/NAME` everywhere credl prints a repository (Bassin also
has a `notifications`). Our own repositories keep their plain names.

Breach records (Québec, Act respecting the protection of personal information in the private sector, as amended by
Law 25, and its regulation on confidentiality incidents): the register of confidentiality incidents is kept at least
**five years** after the date the enterprise became aware of the incident. A record whose credential has any place
in an `mtl` repository keeps 60 months instead of 24.

`credl owners --mirror M --org mtl --paths FILE --csv OUT` checks owners the same way as before.
