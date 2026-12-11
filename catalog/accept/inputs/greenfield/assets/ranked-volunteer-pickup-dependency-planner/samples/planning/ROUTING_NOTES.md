# How we plan the vans (Dan's notes for anyone helping)

- Every driver starts from their base at the start of their shift and must be back at base by the end of it.
- Drive times come from `travel/travel_minutes.csv` (minutes, not symmetric). Nothing else adds travel time.
- At a store: 10 minutes to load. We cannot start loading before the offer's ready time (wait outside if early).
- At a pantry or the depot: 15 minutes to unload. Unloading must start inside one of the pantry's receiving windows
  and finish by the time that window closes. If we arrive early we wait for the window to open.
- Each offer goes to the recipient written next to it. Chilled crates go in the chilled compartment only.
- Van capacity is in crates (ambient and chilled separately) and must never be exceeded at any point.
- A plan is good when every offer that can be collected is collected and delivered, and total driving minutes are as
  low as possible.
