# The best plan

    swarmgrid plan FLOOR TEAM --out PLAN --best --stats

The steps of the plan cannot be fewer. I want to know it, not to hope it.

`--stats` prints at the end on stderr

    stats: looked_at=48211

That is how many times you took a robot (or several) at a place and a time from a list and looked where it could go next, over the whole run.

For the rooms in floors/rooms/ I expect not more than 5,000,000. Trying out all robots at once on room-6 would be more than 30^7 places.
