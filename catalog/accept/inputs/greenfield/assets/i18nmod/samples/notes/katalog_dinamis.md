# Katalog dan kunci dinamis (Arif, Agustus 2025)

Catalogs: locales/en.json and locales/id.json are flat key -> text. Plural keys have .one/.other in English with
{n} for the number. Indonesian has no grammatical plural: translators wrote the plural keys either as .other only,
as the bare key, or (copying the English file) as .one and .other with the same text.

New catalogs locales/en.icu.json and locales/id.icu.json, one JSON object, keys sorted, 2-space indentation, UTF-8
without escapes, newline at the end:
- ordinary keys unchanged;
- plural keys (every key used with tp) become one key without suffix:
  en: "{count, plural, one {<one with {n} -> #>} other {<other with {n} -> #>}}"
  id: the .other text (or the bare key's text) with {n} -> {count}; an Indonesian .one is dropped and listed in
  the run's warnings (keys in a list, sorted).

Dynamic keys (t('order.status.' + status), t(`errors.payment.${code}`)) cannot be rewritten safely yet. R5: those
calls keep using t, imported from a compat shim at packages/shared/src/lang-compat.ts
(import { t } from '@kedai/shared/lang-compat'). In such a file the import becomes the msg import (if the file has
other calls) followed by the shim import on the next line. Dynamic keys only appear in files that import
@kedai/lang directly. The shim is ours to write (t on top of msg).
