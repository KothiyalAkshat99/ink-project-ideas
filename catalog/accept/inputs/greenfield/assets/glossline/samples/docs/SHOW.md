# Showing a sentence

`glossline -n NOTEBOOK show REF...` prints sentences the way linguists do:

    tavi.003  Tavi goes fishing
      Mataruvi  epuma     nelori.
      mataruvi  e-puma    nelori
      person    3SG-come  path
      ‘The person comes along the path.’

* First line: the name, two blanks, the title of the text.
* Then three lines: the words as written, the pieces, the meanings. Pieces that belong to one word are joined; a piece that ends in a hyphen belongs to the next piece, one that
  begins with a hyphen to the one before. The words as written are as many as the joined groups.
* Every word is a column. A column is as wide as its widest of the three, and two blanks stand between columns. Width is what the eye sees: p̃ is one wide, though it is two characters.
  No blanks at the end of a line. The three lines begin with two blanks.
* If the columns do not fit into 78 (the two blanks in front included), as many columns as fit are printed, then the three lines of the rest, and so on.
* Last the translation between ‘ and ’, then an empty line. An empty line after every sentence, also the last.
* A whole text: `show tavi` shows all its sentences in order.

A name that does not exist: a message with the name on the error stream, exit code 2, and nothing else printed.
