# Shim harus pergi (Arif, Januari 2026)

@kedai/lang is being deleted from the registry at the end of January. The compat shim must go, with its last
callers: dynamic keys now use msgDynamic(prefix, rest) from @kedai/i18n (R9):
  t('order.status.' + status)     -> msgDynamic('order.status.', status)
  t(`errors.payment.${code}`)     -> msgDynamic('errors.payment.', code)
The file's import becomes import { msg, msgDynamic } from '@kedai/i18n' (msg only when the file has other calls).
No file may import @kedai/shared/lang-compat, the shim file is gone, and `tsc --noEmit` on the repo must pass.
