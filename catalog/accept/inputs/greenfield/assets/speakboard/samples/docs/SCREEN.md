# The screen

`speakboard show FILE HITS --at MS` prints what she sees at that moment, plain text, so that I can look at it without sitting in her chair. A hit at exactly MS has been done.

    Kitchen                                               12.3 s

     I don't want help |

    [   I want   ] [I don't want] [    more    ] [  all done  ]
         yes             no            help       {go Letters}
      Boudreaux       Maw Maw          Eli           juice
         and          because           ?              !
        {undo}        {clear}        {speak}

* Line 1: the name of the board, the time in seconds with one decimal (cut, not rounded) right-aligned at column 60, with ` s`. Then an empty line. Then one blank, the line of text (all of it, blanks at the end too), and `|`. Then an empty line.
* One line per row. All columns have the width of the longest shown text on this board; in the column the text is centred, an odd blank goes to the right. Around it one character on each side: blanks, or `[` and `]` when it is lit. Between columns one blank. While rows are lit, all cells of the row are lit. No blanks at the end of a line.
  A cell that is not there is not printed.

`speakboard live FILE` is the real thing: the same picture, redrawn, the switch is the space bar.
