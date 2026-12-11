# How I want the flow worked out (Joris, so the numbers are checkable)

- Time runs in whole seconds from the start time of the run (t = 0).
- Routes: shortest by the doors' walk_m (sum along the route), ties by door id. Normal visitors never use the lift or a
  step_free_only door; step-free visitors never use stairs or a door with steps.
- Every door passes people first come, first served. A door of width w (metres) has a flow of 1.3 x w people per
  second; in second t it lets through at most floor(1.3 w (t+1)) - floor(1.3 w t) people. Unused capacity is lost.
- After passing a door a person walks ceil(walk_m / 1.2) seconds, then queues at the next door or has arrived.
- Lift: takes up to 8 waiting people when t is a multiple of 90 s and arrives 30 s later.
- Within a second: first the people who arrive at the building, then the ones who finish walking (in the order they
  started walking), then every door in id order passes its people.
- A person is in the room they last entered (queuing at that room's door counts as in that room).
- Arrival counts per minute are spread evenly over the minute: person k of n arrives k*60/n seconds in (rounded down).
- Destinations go round in the order given (e.g. 12 to hall_a, 5 to cafe, 3 to mezzanine, then again).
- The hallway holds at most 2 people per m2 waiting; when more people queue at D2 than that, the queue is out on the street.
