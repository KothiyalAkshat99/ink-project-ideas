# trucodeck rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_truco | s1 | Turn 3: truco, retruco and vale cuatro with their answers, as the Truco part of docs/REGLAS.md says. | s1.truco_no, s1.truco_si, s1.truco_tarde |
| R_envido | s1 | Turn 4: the envido, real and falta, with son buenas. | s1.envido_buenas, s1.envido_pierde, s1.envido_no, s1.falta_si, s1.los_dos |
| R_mazo | s1 | Turn 5: `mazo`, throwing the cards away. | s1.mazo |
| R_wrong | s1 | Turn 6: a wrong entry in a script stops with exit 2 and the line of the script; nothing is guessed. | s1.mal_carta, s1.mal_retruco |
| R_refuse | s2 | Turn 2: a match file that breaks a rule is refused with exit 2 and `linea N:`. | s2.refuse_card, s2.refuse_turn, s2.refuse_dealt_twice, s2.refuse_answer |
| R_match | s2 | Turn 3: `trucodeck match --seed S` plays a whole match against the machine with the shuffle of docs/BARAJA.md and saves it. | s2.match_15, s2.match_30 |
| R_resume | s2 | Turn 5: a match that stopped half way goes on with `--resume`. | s2.match_resumed |
| R_flor | s2 | Turn 6: with flor, as docs/FLOR.md says, in replay and in match. | s2.flor_15, s2.flor_contra, s2.match_flor |
| R_machine | s3 | Turn 3: the machine decides from the view of its seat and nothing else; `--dump-ai DIR` writes what it was given (docs/DOS.md). | s3.machine_sees_the_view |
| R_curtain | s3 | Turn 5: `match --dos` with a curtain between two people at one keyboard; `--screens FILE` keeps every screen. | s3.curtain |
| R_same_match | s4 | Turn 2: a match against a rival that was stopped and taken up again is the same match, die included. | s4.timbero_resumed |
| R_dichos | s4 | Turn 3: what the rivals say, in turn from dichos/ (docs/DICHOS.md). | s4.dichos |
| R_pista | s4 | Turn 5: `pista`, the coach of docs/PISTA.md, and its line in the match file. | s4.pista, s4.replay_with_hints |
| R_arena | s4 | Turn 6: `trucodeck arena A B` (docs/ARENA.md). | s4.arena_line |
| R_lies | s5 | Turn 3: he lies now and then: some of his trucos are said with nothing, and not most of them. | s5.lies |
| R_play_zorro | s5 | Turn 4: `match --rival zorro`, with flor too. | s5.zorro_same_seed |
| R_repaso | s6 | Turn 3: `trucodeck repaso FILE`, the answers of J1 looked at afterwards (docs/REPASO.md). | s6.repaso_junio18, s6.repaso_old_hints, s6.repaso_wild |
| R_revancha | s6 | Turn 5: `match --revancha FILE`, the same cards from the other chair (docs/REVANCHA.md). | s6.revancha |
| R_open_mazo | s7 | Turn 3: a mazo in the open first baza without envido or flor costs one point more (docs/DEL-BAR.md). | s7.mazo_viernes_3, s7.mazo_30, s7.mazo_flor |
| R_go_on | s7 | Turn 5: a bar match that stopped when they closed can be finished at home with --resume. | s7.go_on |
| R_uy_flor | s8 | Turn 3: flor with piezas, as docs/URUGUAY.md says. | s8.wild_same, s8.flor_nacho, s8.flor_contra, s8.flor_achico |
| R_uy_match | s8 | Turn 4: `match --reglas uy` against the rivals. | s8.match_manso_flor, s8.match_timbero |
| R_version | s8 | Turn 6: a file of a version it does not know is refused. | s8.version_3 |
| R_senas | s9 | Turn 3: the señas: only the partner sees them (docs/CUATRO.md). | s9.sena_partner, s9.view_four, s9.sena_secret |
| R_cuatro_match | s9 | Turn 4: `match --cuatro`: me, Elsa, my partner Rulo and Tincho. | s9.match_15, s9.match_30 |
| R_people | s10 | Turn 3: people play their own matches: a finished file in --dir counts, otherwise the match is pendiente. | s10.people_pending, s10.people_played |
| R_libre | s10 | Turn 4: an odd number of players, one rests every fecha (libre). | s10.seven_players |
| R_final | s10 | Turn 5: `--final`, semifinals and final after the table. | s10.final, s10.final_seven |
