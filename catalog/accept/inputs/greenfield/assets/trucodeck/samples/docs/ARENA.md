# Rivals against each other

`trucodeck arena A B --matches N --seed S [--to 15] [--save DIR] [--stats]` plays N matches. Match i (from 1) uses the
seed S + i - 1. A is J1 in the odd matches and J2 in the even ones. Last line on stdout: `manso 34, timbero 16`, the
matches each one won. `--save DIR` writes every match as DIR/0001.truco, DIR/0002.truco, ...
