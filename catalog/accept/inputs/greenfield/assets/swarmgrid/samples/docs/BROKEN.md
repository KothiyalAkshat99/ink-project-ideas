# When one breaks down

    swarmgrid repair PLAN --broken efe@14 --out NEWPLAN

At time 14 efe stops where the plan has it at that moment, and stays there for ever. Nothing before and at time 14 can be changed, for anybody.

- The new plan has no meetings, and everybody else gets to all his squares.
- Every robot whose line changes needs a message over the bad radio, and a person in between who jumps. So: as few changed lines as possible. The broken one does not count. The fewest, not just few; I check it with pencil and paper.
- Among those, the fewest steps you find are fine, I do not need a proof of that.
- It prints `changed: ama chidi` in the order of the team (`changed: nobody`), then `steps 431`.
- The line of efe ends at time 14. If it has arrived before, it just stays, nothing changes.
- If somebody cannot get to his squares any more because efe stands on one of them or in the only way: exit code 3, the name, and no plan.
