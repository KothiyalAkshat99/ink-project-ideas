# How stet counts things (agreed with the copy editors)

- A round is one complete file of a chapter: r1 = volume editor's draft, r2 = copy-edit, r3 = volume editor's reply.
- Paragraphs are the blocks separated by blank lines; headings (lines starting with #) are not paragraphs. Paragraph
  numbers are those of round 1, counted from 1 in the chapter. In chapters with sections (## headings) a paragraph is
  also known as section + number within the section.
- Tokens are words (letters, digits, apostrophes inside a word), single punctuation characters and runs of spaces.
  One edit is a maximal run of changed tokens inside one paragraph. A paragraph that changes position as a whole is
  one move edit; changes inside it are separate edits that depend on the move.
- Accepting an edit applies it; rejecting keeps the earlier round's text. Accepting every r1->r2 edit must give r2
  byte for byte; rejecting every one must give r1.
- Output files: the heading lines and paragraphs joined by one blank line, ending with a single newline.
- Evidence copy: the same text with CriticMarkup for every edit ({++added++}, {--removed--}, {~~old~>new~~}),
  followed by {>>accepted<<} or {>>rejected<<}.
