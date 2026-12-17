# Together

    swarmgrid plan FLOOR TEAM --out PLAN

A plan in which nobody meets anybody, by the two rules of docs/ALONE.md. It prints `steps 412` and, for my feeling, `alone 388`, the sum if everybody had the floor for himself. It need not be the best one.

There are corners where taking one robot after the other does not work, however you order them: somebody has to make room for somebody who comes later and go back again. Those corners exist in our hall, see floors/pocket.txt.

If there is no plan because a robot cannot even reach its squares: exit code 2 and its name.
