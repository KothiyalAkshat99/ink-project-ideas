# schedule SS-W33-04  date=2025-08-14  author=field planner  purpose=week 33
# step  time  action  device  role
1    08:00  close        NOP-1312-1313 role=control
2    08:10  open         RMU-1312-28  role=field
3    08:20  open         RMU-1312-29  role=field
4    08:30  prove_dead   N-1312-28    role=field
5    08:32  apply_earth  ES-1312-28   role=field
6    12:00  close        RMU-1312-28  role=field
7    12:05  remove_earth ES-1312-28   role=field
