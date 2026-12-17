# Contracted braille, as much of it as I want

This is a part of Unified English Braille, the part my readers use. Nothing else is contracted. `--contracted` switches it on.

## Word signs

Used when the word stands alone: no letter, digit or apostrophe touches it, other signs may. An apostrophe behind it is fine when s, d,
t, ll, re or ve follows and then the word ends: it’s `x's`, can’t `c't`.

but b, can c, do d, every e, from f, go g, have h, just j, knowledge k, like l, more m, not n, people p, quite q, rather r, so s, that t,
us u, very v, will w, it x, you y, as z; child `*`, shall `%`, this `?`, which `:`, out `\`, still `/`; and `&`, for `=`, of `(`, the `!`, with `)`.

be `2`, were `7`, his `8`, was `0`, enough `5`, in `9` are used only with a blank (or the beginning or end of the text) on both sides: they
are lower signs and get lost next to a comma.

A letter that stands alone and is only a letter gets `;` in front, so that nobody reads "but" for b: `;b`. Not a, i and o, which mean
nothing else.

## Signs inside words

Going through a word from left to right, at every place the first of these that fits is used:

1. at the beginning of a word, if something follows: con `3`, dis `4`, be `2`
2. anywhere: and `&`, for `=`, the `!`, with `)`, ing `+` (not at the beginning), of `(`, ch `*`, gh `<`, sh `%`, th `?`, wh `:`, ed `$`, er `]`, ou `\`, ow `[`,
   st `/`, ar `>`, en `5`, in `9`
3. between two letters of the word: ea `1`, bb `2`, cc `3`, ff `6`, gg `7`

If what comes out consists of lower signs only (`1 2 3 4 5 6 7 8 9 0`), the word is spelled: in. is `in4`.

## Where they are not used

* Across the place where two parts of a word meet. `tables/parts.txt` marks those places with a dot: `hot.house` gives `hoth\se`. An entry holds
  for every word that begins with it.
* In names (`tables/names.txt`): Thapelo `,thapelo`.
* In a run of letters that touches a number: 4th `#dth`.
* In words with capitals in the middle: WhatsApp `,whats,app`. A capital at the beginning or a word all in capitals changes nothing: `,!`, `,,!`.
* In Setswana. Setswana braille is letter for letter, and go, se and mo are whole words there. `{tn: ke a go rata}` marks Setswana in an English
  text, `{en: ...}` English in a Setswana text, one may stand in the other, and `@lang tn` on the first line says that the whole file is Setswana.
  The marks themselves are not written.
