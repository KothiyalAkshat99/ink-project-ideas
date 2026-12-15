Niamh's notes for quotecheck

- sources/<key>/page-NNN.txt are `pdftotext -layout` per PDF page (I split them with my own script).
  source.json says which PDF page printed page 1 is (the Department's report has four front pages).
- sources_old_pdfs/ = older reports I re-extracted from scanned/old PDFs: ligatures, curly apostrophes,
  words broken at line ends. Same layout otherwise.
- refs.json is the Better BibTeX CSL-JSON export of the "Rent pressure 2025" Zotero collection.
- Drafts are Pandoc Markdown, one paragraph per line (VS Code soft wrap).
