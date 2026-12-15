# Error classes for the clustering view (Hiwot, Jan 2026)

After normalisation, align reference and output (minimum edits) and give every edit one class:
- order      substitution inside one consonant row (same consonant, other vowel order), e.g. ለ -> ሉ
- palatal    substitution with the palatalised partner row, same order: ተ/ቸ ነ/ኘ ሰ/ሸ ዘ/ዠ ደ/ጀ ከ/ኸ
- homophone  substitution between homophone rows that the line's profile keeps apart (Tigrinya ሀ/ሐ, አ/ዐ)
- space      a space missing or extra
- punct      a punctuation mark replaced, missing or extra
- delete     a letter missing          insert   an extra letter          other    anything else
Count per model and class; show the most frequent confusion pairs under each class.
