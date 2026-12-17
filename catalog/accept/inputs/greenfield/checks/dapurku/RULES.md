# dapurku rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person brings it up in that turn).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_write | s1 | Turn 3: `beli`, `pakai`, `buang` write a line into the log, and refuse to use or throw more than there is, as docs/STOCK.md ("Writing from the phone") says. | s1.write_log, s1.too_much, s1.too_late |
| R_waste | s1 | Turn 5: `dapurku terbuang rumah YYYY-MM` adds up what was thrown away (docs/STOCK.md, last part). | s1.wasted, s1.wasted_k2 |
| R_masak | s2 | Turn 3: `masak DISH [--untuk N]` takes everything out at once, scaled, or nothing (docs/COOKING.md). | s2.masak, s2.masak_says, s2.masak_nothing |
| R_hampir | s2 | Turn 5: `hampir`: dishes for which exactly one thing is missing (docs/COOKING.md). | s2.hampir |
| R_nilai | s2 | Turn 6: `nilai`: 1 to 5 from everybody, the average behind the dish in `bisa` (docs/COOKING.md). | s2.nilai |
| R_ukur | s3 | Turn 3: `dapurku ukur rumah 3 genggam bawang-merah siung` (docs/UNITS.md, last part). | s3.ukur_1, s3.ukur_2, s3.ukur_3, s3.ukur_4, s3.ukur_5, s3.ukur_no |
| R_sisa | s3 | Turn 5: `sisa`: she looked, and this is what there is (docs/LOOKED.md). | s3.looked, s3.looked_cmd |
| R_stalls | s4 | Turn 3: with lapak.txt the list is grouped by stall and rounded up to what they sell (docs/SHOPPING.md, "Stalls"). | s4.stalls, s4.stalls_big |
| R_sms | s4 | Turn 5: `--sms`: the list cut into messages of at most 150 characters (docs/SHOPPING.md, "SMS"). | s4.sms, s4.sms_short |
| R_fixed | s5 | Turn 3: days that are fixed (rumah/minggu.txt, end of docs/WEEK.md). | s5.best_3, s5.best_4, s5.tried_3 |
| R_words | s6 | Turn 3: `tidak-mau` and `mau-lagi` (docs/EATING.md, "Say it in words"). | s6.words, s6.words_cmd |
| R_makan | s6 | Turn 5: `--makan` in `bisa` and `hampir` (docs/EATING.md, last line). | s6.makan, s6.makan_hampir |
| R_hp | s7 | Turn 3: lines written by the program carry the phone and its next number (docs/TWO-PHONES.md, first part). | s7.hp_lines |
| R_dobel | s7 | Turn 5: `dapurku dobel rumah`: what both bought on the same day (docs/TWO-PHONES.md, last part). | s7.dobel, s7.dobel_none |
| R_periksa | s8 | Turn 3: `dapurku periksa` lists broken lines, numbers used twice and strange dates (docs/BROKEN.md). | s8.periksa, s8.periksa_taken, s8.periksa_fine |
| R_geser | s8 | Turn 5: `dapurku geser` corrects a wrong clock (docs/BROKEN.md, last part). | s8.shifted, s8.shift_later |
| R_why_not | s9 | Turn 3: when there is no such week, every meal for which no dish is allowed at all is named (docs/RULES.md, last part). | s9.why_ram01, s9.why_ram02, s9.why_ram03 |
| R_stalls10 | s10 | Turn 3: lapak.txt, harga.txt, minggu.txt and aturan.txt of a kitchen work on top of the base's (docs/BASE.md). | s10.butet_list, s10.siti_list |
| R_beda | s10 | Turn 5: `dapurku beda butet` (docs/BASE.md, last part). | s10.beda, s10.beda_same |
