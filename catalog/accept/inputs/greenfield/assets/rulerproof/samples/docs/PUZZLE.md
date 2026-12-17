# Friday puzzles

A puzzle is a file:

    puzzle The middle
    use basic.ruler
    A = point 0 0
    B = point 4 0
    solution
    M = middle A B
    goal M
    best 4

What stands before `solution` is given. After it stands one way to do it, with any tools. `goal` names what has to be made, one or more points. `best` is the fewest steps I know.

A student sends a file with steps only, without `use` and without tools of their own:

    rulerproof puzzle puzzles/middle.puzzle friday/pema.ruler

- Only `line`, `circle` with two points, and `meet`. No `point`. Anything else: exit code 2 and the line, as in docs/WRONG.md, `point is not allowed here`.
- `line` and `circle` cost one step each, `meet` nothing.
- The student calls the result as in `goal`. If there is no such name: `M is missing`, exit code 1.
- It is solved if the points are the same, not only where A and B stand in the file but also in ten other places which the program chooses itself. If the student's construction cannot be made in one of them, that is not solved.

Printed: `solved in 5 steps, the best is 4`, or `solved in 4 steps, as good as the best`, or `solved in 3 steps, better than the best`. If not solved, exit code 1: `not solved`, and then the places of the free points where it goes wrong, as `A = 0 0`.
