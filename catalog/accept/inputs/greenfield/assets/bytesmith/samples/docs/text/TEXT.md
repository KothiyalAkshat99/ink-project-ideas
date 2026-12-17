# The machine's letters

The Maritsa has seven bits for a letter, and somebody in Plovdiv decided that nobody needs small Latin ones. From $60 on it has the thirty Bulgarian capitals, in the order of the alphabet and not like other machines:

    $60  А Б В Г Д Е Ж З И Й К Л М Н О П
    $70  Р С Т У Ф Х Ц Ч Ш Щ Ъ Ь Ю Я № █

- `.text "ДОБЪР ДЕН, 2 ЛЕВА"` and `'Ж'` take them. Sources are UTF-8. Small Cyrillic letters become large ones, small Latin ones too.
- А and A look the same and are $60 and $41. The program is not to guess.
- A letter the machine does not have (ы, é, €): a mistake, with FILE:LINE: and the letter.
- Names of labels may be Cyrillic as well, `начало:`; there large and small are different, as with Latin ones.
