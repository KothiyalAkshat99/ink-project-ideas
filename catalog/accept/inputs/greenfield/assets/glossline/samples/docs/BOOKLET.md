# The booklet for the school

`booklet --title TITLE --out F.txt` prints the dictionary for the school's printer: plain text, pages of 56 lines.

* First line of a page: the title on the left, the first and the last word of the page on the right, with a – between them, right edge at 72. Second line empty. Then two columns of 52 lines. Then an empty line, and the page number in the middle:
  blanks in front of it, half of what is left of 72, rounded down. A form feed after every page, also the last.
* A column is 35 wide, two blanks between. The left column is filled first. The last page is filled the same way; empty lines stay empty.
* An entry: `nelori (n) path. Bis. rod.` Without Bislama that part is missing. Lines are filled with whole words; the other lines of an entry begin with two blanks. An entry is not cut: if it does not fit into the rest of a column, it
  goes to the next one.
* Order: alphabetical, hyphens and capitals and marks over letters not minded; if that is equal, by number.

## Bislama to our language

`booklet --bislama` does the same the other way round: `rod: nelori (path)`. Entries without Bislama are left out; the same Bislama word gives one entry with all words, by number, separated by `; `: `rod: nelori (path); nelori (custom way)`. The words at the top of the page are Bislama then.
