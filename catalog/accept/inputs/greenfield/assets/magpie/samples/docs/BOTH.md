# My notes and the newspaper

    magpie find --store store --store big "metro"

asks several stores at once. The result is one list, by the rules of docs/FIND.md, with the name of the store (the last part of its path) and a colon before the path:

    9  1981-03-08  store:1981/metro-opens.txt  Նստում ենք մետրո
    4  1981-03-07  big:1981/03/0412.txt  Открыто движение
    2 of 2 notes

- The same points as alone: nothing depends on how many stores there are. Equal points and date: in the order in which I named the stores, then the path.
- `--limit` counts for the whole list, the last line for all stores together. With a single `--store` nothing changes, no name in front.
- A piece that is in two stores, with the same title, date and text letter by letter, is shown once, from the store named first, and counted once.
- A source that is forgotten in one of the stores that were named is not shown from any of them, as long as they are asked together.
- If one of the stores is not there: the others answer, and on stderr `not there: big`, exit code 3.
