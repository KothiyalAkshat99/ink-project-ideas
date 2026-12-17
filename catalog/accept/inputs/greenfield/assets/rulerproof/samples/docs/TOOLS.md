# My own tools

Euclid does the middle of a line once, and from then on he says "let it be cut in two".

    tool middle A B -> M
      c = circle A B
      d = circle B A
      P = meet c d left
      Q = meet c d right
      g = line P Q
      h = line A B
      M = meet g h
    end

    M = middle K L
    P Q = thirds K L

- A tool gets points, lines or circles and gives back one or more of the things made in it. Names inside are its own: the caller cannot see `c`, and the tool cannot see the caller's things, only what it was given.
- A tool may use tools that were defined before it, also in another file. It cannot contain `point`, `say` or `ask`, and not itself.
- `use basic.ruler` takes the tools of another file, looked for next to the file in which the line stands. Such a file may `use` others. A file that is used twice is read once. Anything in it that is no tool is ignored.
- A word that is the name of a step (`line`, `meet` ...) cannot be the name of a tool.
