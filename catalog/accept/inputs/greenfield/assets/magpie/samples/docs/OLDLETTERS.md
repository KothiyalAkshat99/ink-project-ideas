# Notes from before UTF-8

In the nineties every machine had its own letters. A folder with old notes has a file `letters.txt` that says which, for that folder and everything below (the nearest one counts):

    koi8-r

Possible are `koi8-r`, `windows-1251`, `armscii-8` and `utf-8`. Without such a file it is UTF-8. A byte that means nothing in the named set becomes `?` and separates words. A UTF-8 mark at the beginning of a file is
thrown away, also there. Lines may end with CR LF.

The head of old notes is written in the same letters. `index` says at the end on stderr how many notes had to be translated: `translated: 41`.

ARMSCII-8 is in no library, so here it is. Below 0x80 it is ASCII.

| bytes | what |
|---|---|
| A2 | `և` |
| A3 | `։` |
| A4 A5 | `)` `(` |
| A6 A7 | `»` `«` |
| A8 | `—` |
| A9 | `.` |
| AA | `՝` |
| AB | `,` |
| AC | `-` |
| AD | `֊` |
| AE | `…` |
| AF | `՜` |
| B0 | `՛` |
| B1 | `՞` |
| B2 B3, B4 B5, ... FC FD | `Ա ա`, `Բ բ`, ... the 38 letters in the order of the alphabet, the large one first: Ա Բ Գ Դ Ե Զ Է Ը Թ Ժ Ի Լ Խ Ծ Կ Հ Ձ Ղ Ճ Մ Յ Ն Շ Ո Չ Պ Ջ Ռ Ս Վ Տ Ր Ց Ւ Փ Ք Օ Ֆ |
| FE | `՚` |
