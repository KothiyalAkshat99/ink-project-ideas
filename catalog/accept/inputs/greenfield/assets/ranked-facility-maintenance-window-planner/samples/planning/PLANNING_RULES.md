# Shutdown planning rules (Siobhan)

- Only work orders with Status APPR are planned. CANC rows are ignored; a COMP predecessor counts as done.
- A job may start when all its predecessors have finished. Nothing in an area starts before the area is handed to
  maintenance (production_rundown.csv).
- Crews: a job needs a crew with its Craft as a skill, free for the whole job, and the job must fit inside one of
  that crew's shifts (no job is split across shifts).
- Planning order: take the lowest WO number among the jobs whose predecessors are all planned; put it at the earliest
  quarter hour where every rule holds; if two crews could take it then, the lower crew id. A job nobody can do, and
  anything waiting on it, is unresolved with a reason.
- An isolation point is locked from the first start to the last finish of the jobs that list it.
