# Migrasi @kedai/lang -> @kedai/i18n (Arif, Juli 2025)

Old API (@kedai/lang): t(key, params?), tp(key, n, params?) for plurals, fmtDate(date, zone?).
New API (@kedai/i18n): msg(key, params?) with ICU messages; plurals are msg(key, { count: n }).

The rewrite must change ONLY what it has to: callee names, the import, the plural argument. Quotes, spacing, line
breaks, comments, trailing commas and everything else stay byte for byte. Files without old-API imports are not
touched (not even re-saved). Text inside comments and strings is never rewritten; t or tp that is not the imported
binding (a parameter named t, tracker.t, a local t) is not rewritten.

Rules (ids are used in reports):
R1  import { t[, tp] } from '@kedai/lang'  ->  import { msg } from '@kedai/i18n'
    (a file importing from its package's barrel '../i18n' keeps importing from '../i18n')
R2  t('key')                      -> msg('key')
R3  t('key', { ... })             -> msg('key', { ... })
R4  tp('key', n)                  -> msg('key', { count: n })   (only the second argument is wrapped, in place)
R8  barrel: export { t, tp } from '@kedai/lang'  ->  export { msg } from '@kedai/i18n'
N0  a line that mentions t( but is left alone (comment, string, another object's t)
