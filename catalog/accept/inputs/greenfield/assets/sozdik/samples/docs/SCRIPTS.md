# Three scripts

My great-grandmother wrote with Arabic letters, my grandmother learnt to read in Latin ones, I grew up with Cyrillic. Kyrgyz
people in Xinjiang write with Arabic letters today. It is one language.

| Cyrillic | Latin (schoolbook of 1932) | Arabic | | Cyrillic | Latin | Arabic |
|---|---|---|---|---|---|---|
| а | a | ا | | п | p | پ |
| б | b | ب | | р | r | ر |
| в | v | ۋ | | с | s | س |
| г | g | ع or گ | | т | t | ت |
| д | d | د | | у | u | ۇ |
| е, э | e | ە | | ү | y | ۉ |
| ё | jo | يو | | ф | f | ف |
| ж | c | ج | | х | h | ح |
| з | z | ز | | ц | ts | تس |
| и | i | ى | | ч | ç | چ |
| й | j | ي | | ш | ş | ش |
| к | k | ق or ك | | щ | şç | شچ |
| л | l | ل | | ы | ь | ى |
| м | m | م | | ю | ju | يۇ |
| н | n | ن | | я | ja | يا |
| ң | ꞑ | ڭ | | ъ, ь | nothing | nothing |
| о | o | و | | | | |
| ө | ɵ | ۅ | | | | |

* The Latin ь stands for ы. We type it with the same key as the Cyrillic ь, so it is that character in the files.
* Arabic ق and ع are the к and г of back words, ك and گ those of front words. The vowel that follows decides, wherever it
  comes in the word; if none follows, the nearest one before. Back: а о у ы я ё ю. балык is بالىق, китеп is كىتەپ.
* Arabic ى is both и and ы. So تىش is tooth (тиш) and outside (тыш), and both readings must come out.
* A word that begins with a vowel may carry a ئ in front. It is a seat, not a letter: ئات is ات is ат.

`analyse` takes a word in any of the three and answers with the Cyrillic root; the word before the colon stays as it was
typed. The order of readings is the one of docs/ENDINGS.md.
