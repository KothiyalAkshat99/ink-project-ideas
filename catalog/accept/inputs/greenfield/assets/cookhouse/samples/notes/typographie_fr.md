# French typography for cooked strings (loc team Montreal + the publisher's style sheet, March 2026)

The European publisher wants fr-FR as well. The two French locales do NOT follow the same rules:

fr-FR (publisher's style sheet)
- narrow no-break space U+202F before ; ! ?   and U+00A0 (no-break space) before :
- « and » with U+202F inside: « Bonjour »

fr-CA (Office québécois de la langue française usage, our loc team)
- U+00A0 before :   and NO space before ; ! ?  (remove a space a translator typed)
- « and » with U+00A0 inside

Both
- Any space the translator typed before the mark (U+0020, U+00A0, U+202F) is replaced by the right one (or removed).
- A run of marks (?! or !!!) gets the space before the first mark only; a mark at the start of a text gets none.
- A colon between two digits (10:30) is left alone.
- Text inside {...} placeholders (any depth) and inside <tags> is never touched; the marks around them are.
- en is never changed.
Apply at cook time to the cooked string tables; the preview shows the cooked text.

Sorted lists (the codex menu, keys codex.*): cooked as <name>.<locale>.idx, the keys in the order of their values:
- primary: letters compared without accents and case; œ = oe, æ = ae; spaces, hyphens and apostrophes ignored;
- then accents: none < acute < grave < circumflex < diaeresis < cedilla < any other, letter by letter -
  fr-FR and en from the start of the word, fr-CA from the END of the word (côte before coté);
- then case: lowercase before uppercase, letter by letter; last, the text's code points.
