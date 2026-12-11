Reading order rules for readorder (Yusuf, production)

Book order: the spine, skipping itemrefs with linear="no" (nav, appendix), then document order inside each
content document. That is what NVDA and VoiceOver read when you just keep going.
A block is an element with an id among h1-h4, p, figure, figcaption, aside, div, li, blockquote, table.
Sections are containers, not blocks. Blocks inside an aside or a figure come right after it.
Hidden: anything with the hidden attribute or aria-hidden="true", and everything inside it, is not read
and not a valid nav target.
Interruption: a p whose text does not end a sentence (. ? ! : ) or a closing quote), followed by other blocks
of the same parent before the next p of that parent.
Moving a block that sits between a broken paragraph and its continuation (class="cont") joins the two:
the continuation's text goes onto the first paragraph (one space) and the continuation is removed.
Captions: a figcaption belongs to its figure; a p referenced by a figure's aria-labelledby belongs to that
figure and moves with it, right after it. Never match captions by text.
Footnotes: every footnote needs at least one noteref pointing to it.
Tab order: links (a with href) not hidden and without tabindex=-1; positive tabindex first in ascending order
(ties in document order), then the rest in document order. Reading order of the same links is document order.
Text of a block for comparisons: all its text, whitespace collapsed (hidden parts included when mapping).
Mapping anchors to a vendor revision: same text (whitespace collapsed); or the old text is two new blocks
joined with one space (split; a heading may sit between them); or an old paragraph and its continuation
joined make one new block (merged); or at least 0.8 word-set overlap (lowercase words, intersection / union) for small edits;
figures by image file. Otherwise gone.
Move lists from ProdTrack name the anchors they were logged against; refuse requests whose block is gone or
split, apply the rest in order, and report each.
EPUB out: mimetype first and stored (not deflated), like the vendor's.
