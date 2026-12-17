# What a scanned page looks like

What Nurbek's scanner program leaves in a page, and what it means:

| in the file | what it is |
|---|---|
| U+FEFF at the very start | nothing; it does not count as a column |
| lines ending with CR LF | lines |
| и followed by U+0306, e followed by U+0308 and so on | one letter, й, ё (composed form) |
| U+0301 after a vowel | a stress mark for learners; nothing |
| U+00AD inside a word | a soft hyphen; nothing |
| a word whose last thing on the line is `-` or U+00AD | it goes on with the first word of the next line; joined without the hyphen; its place is where it began |
| latin a c e o p x y A B C E H K M O P T X Y inside a word that has at least one Cyrillic letter other than ь | the Cyrillic letters that look like them |

Places stay places in the file as it is: line and column of the first character of the word, every character of the file
counted except the U+FEFF. In the list of unknown words the word is printed repaired. A word with only latin letters is
Latin script, not a broken Cyrillic word.
