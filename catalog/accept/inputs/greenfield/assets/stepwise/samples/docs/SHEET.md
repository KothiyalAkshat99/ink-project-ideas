# Without a computer

Forty-one pupils, twelve laptops, and on some days no power. `step sheet FILE --out F.txt` makes a page where they are the computer.

    price.step                              Name: ____________________

     1  set price to 12.50
     2  set total to 0
     3  repeat 3 times
     4    set total to total + price
     5  end

    step  line  price  total  asks    says
       1     1  12.5
       2     2         0
       3     3                1 of 3
       4     4         ____
       5     3                ____

* First line: the name of the file without folders, `Name: ` and 20 `_`, which begins at column 41. Empty line. The program: the number of the line, right-aligned in 2, two blanks, the line as it is. Empty line.
* The table: one line per step of the program itself (what own words do inside is left out, the step that uses them is there). Columns: step and line, right-aligned, then every name of the program in the order in which it gets its first value, `asks` if there is a condition or a loop (`yes`, `no`, `2 of 3`, `done`; `for each`: `next` and `done`), `says` if something is said. Two blanks between columns, a column is as wide as the widest thing in it on the page with the answers, at least 4. The number is that of docs/STEPS.md. No blanks at the end of a line.
* A cell has something in it only if this step gave the name a value or said something (a question: with its answer). Lists: the whole list. The first three steps are filled in; from the fourth on there is `____` for what they have to find out. With `--answers`: everything filled in.
* More than 40 lines in the table, more than 99 lines of program or wider than 80: that is no lesson. Nothing is written, it says which of the three, exit code 1.
