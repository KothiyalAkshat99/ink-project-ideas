# String tables (localisation, Montreal; for the cooker)

strings/*.tsv: UTF-8, tab separated, header row key, en, fr-CA (more locales may follow as columns).
Cook one file per locale: out/<platform>/strings/<name>.<locale>.str
Layout: "STR1", u8 platform, u8 0, u16 0, string locale, u32 count, entries sorted by key bytes: string key,
string value (the text as written; the engine resolves placeholders at run time).

Placeholders: {name} or {n, plural, one {...} other {...}} (# inside a form is the number). The en and fr-CA texts of
one key must use the same placeholder names; a mismatch must be reported (key and the names that differ) and must
fail the cook unless --allow-mismatch.

Plural forms (as the engine picks them): en uses "one" for 1 and "other" for everything else; French uses "one" for
0 and 1 ("0 vie restante"), "other" from 2.

Since 2023 the Charter of the French language requires our games sold in Québec to ship complete French; QA from
the Office's checklist reads every fr-CA string, so the preview must show exactly what the engine will show.
