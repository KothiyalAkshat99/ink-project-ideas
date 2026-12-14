# Normalisation before scoring (Hiwot, 2 Dec 2025; for the lab's eval harness)

Applied to reference and model output alike.

All languages
- Unicode NFC. Two Ethiopic word spaces ፡፡ are how many typists write the full stop: read them as ።.
  A single ፡ counts as a space; runs of whitespace become one space; trim.
- Punctuation is kept and scored (። ፣ ፤ ፥ ፦ ፧ and Latin punctuation): a wrong full stop is an OCR error.

Amharic (am): fold the homophone letters, every order of the row (not the 8th, labialised, form):
- ሐ and ኀ -> ሀ;  ሠ -> ሰ;  ዐ -> አ;  ፀ -> ጸ
  (Amharic writers use them interchangeably; a model must not be blamed for ሀገር vs ሃገር vs ሐገር.)

Metrics
- CER = character edit distance (Levenshtein, unit costs) / reference characters, after normalisation, in
  code points.
- WER = the same on tokens: split on spaces; each punctuation mark is its own token.
- Report per set, per language, per page quality (manifest column), and overall; two decimals in percent.
