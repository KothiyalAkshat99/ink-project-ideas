# Good enough, and I know how good

With fifty robots on the big floor the best plan takes until Christmas. But a plan is worth nothing to me if nobody can say how far it is from the best.

    swarmgrid plan FLOOR TEAM --out PLAN --within 1.1 --stats

- The plan has at most 1.1 times the steps of the best plan, whatever that is. The factor can be anything from 1 up; `--within 1` is `--best`.
- It prints after `steps` a line `at least 1934`: a number of steps of which you have proved that no plan has fewer. So `steps` is at most 1.1 times this number. I will check both: one against the other, and the second against what I know.
- For the floors in floors/big/ not more than 500,000 `looked_at` (docs/BEST.md).
