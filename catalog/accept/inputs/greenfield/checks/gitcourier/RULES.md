# gitcourier rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_look | s1 | Turn 3: `gitcourier look STICK`, what is on it (docs/LETTER.md, Looking). | s1.look |
| R_tags | s1 | Turn 4: tags go along (docs/LETTER.md, Tags). | s1.tags |
| R_open | s1 | Turn 5: `gitcourier open`, for a school that has nothing yet (docs/LETTER.md, A new school). | s1.open |
| R_push | s2 | Turn 3: `git push` to the stick (docs/REMOTE.md, Pushing). | s2.push, s2.push_odd |
| R_name | s2 | Turn 4: `gitcourier stick NAME PATH`, and names in all commands (docs/REMOTE.md, By name). | s2.name |
| R_both | s3 | Turn 3: two versions of a file both stay (docs/SCHOOLS.md, Both stay). | s3.both, s3.both_wild_3, s3.both_wild_5 |
| R_visit | s3 | Turn 4: `gitcourier visit`, with names (docs/SCHOOLS.md, A visit). | s3.visit |
| R_file | s4 | Turn 3: to open a file in a commit (docs/NEWS.md, Reading a file). | s4.file |
| R_thanks | s4 | Turn 4: thanks, that travel with the letters (docs/NEWS.md, Thanks). | s4.thanks |
| R_room | s5 | Turn 3: no room on the stick (docs/PULLED.md, No room). | s5.room |
| R_clean | s5 | Turn 4: `gitcourier clean` (docs/PULLED.md, Cleaning). | s5.clean |
| R_each | s6 | Turn 3: a password for each school, `--for FILE` (docs/EXAM.md, One for each). | s6.each |
| R_publish | s6 | Turn 4: `gitcourier publish`, after the day (docs/EXAM.md, After the day). | s6.publish |
| R_who | s7 | Turn 3: `gitcourier who` (docs/ROOM.md, Who knows what). | s7.who |
| R_forget | s7 | Turn 4: `gitcourier forget SCHOOL` (docs/ROOM.md, Those who do not come back). | s7.forget |
| R_wash | s8 | Turn 3: `gitcourier wash STICK...`, the nineteen in the drawer (docs/VISITS.md, Wash). | s8.wash |
| R_ways | s8 | Turn 4: `look --ways`, schools and numbers (docs/VISITS.md, Without names). | s8.ways |
| R_songs | s9 | Turn 3: several repositories on one stick (docs/TWO.md, Letter 2). | s9.songs, s9.all |
| R_tomorrow | s9 | Turn 4: letters of a version that does not exist yet (docs/TWO.md, A letter from tomorrow). | s9.tomorrow |
| R_known | s10 | Turn 3: `--known`, when he can know it (docs/FERRY.md, And when do I know). | s10.ferry_known, s10.may_known, s10.june_known |
| R_by | s10 | Turn 4: `--by`, the last moment (docs/FERRY.md, By when). | s10.ferry_by, s10.may_by, s10.july_by |
