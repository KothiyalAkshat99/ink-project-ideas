# Moving the library over

`dotwise library OLD_DIR --out NEW_DIR --report FILE` goes through the files of OLD_DIR in alphabetical order. Nothing in OLD_DIR changes.

* A `.brf` file in the old code (docs/OLDCODE.md) is read, gets its capitals back and is written twice: as print, `NAME.txt`, in the form of
  docs/READING.md, and embossed anew, uncontracted, 40 cells by 25 lines, as `NAME.brf`.
* Capitals: the first letter of every paragraph and heading, the first letter after a word that ends in . ! ? or … (other signs may follow the
  stop), and the names in `tables/names.txt`, wherever they stand.
* A `.brf` file that is not in the old code is copied as it is.
* Any other file is left where it is.

The report:

    kgalagadi.brf: 6 pages old, 5 new; 12 words taken apart; 4 names
      page 2: unknown sign ^
    letter-2019.brf: new code already, copied
    readme.txt: left alone, not braille
    1 converted, 1 copied, 1 left alone

"Words taken apart" counts to, into and by that were written together with the next word. "Names" counts the words that were found in
`tables/names.txt`. The words of the report never change with the numbers: 1 pages, 1 names. A sign the old code does not have is listed once per page, pages in order, signs in the order of their character codes, and becomes ? in the text.
