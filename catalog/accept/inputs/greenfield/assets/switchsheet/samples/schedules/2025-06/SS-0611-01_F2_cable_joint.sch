# schedule SS-0611-01  date=2025-06-11  author=field planner D. Achterberg  purpose=cable joint F2 N-F2-3/N-F2-4
# step  time  action  device  role
1    08:30  close        NOP-12       role=control
2    08:41  open         RMU-F2-3     role=field
3    08:55  open         RMU-F2-5     role=field
4    09:05  prove_dead   N-F2-3       role=field
5    09:07  apply_earth  ES-F2-3      role=field
6    09:12  prove_dead   N-F2-4       role=field
7    09:14  apply_earth  ES-F2-4      role=field
