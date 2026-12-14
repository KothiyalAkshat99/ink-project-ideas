// cart/utils/StatusFormulir0086.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFormulir0086(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.action'));
  lines.push(t('cart.header.hint'));
  lines.push(t("cart.detail.notice", { amount: fmtRp(total) }));
  lines.push(t('cart.detail.caption'));
  lines.push(t('cart.list.note', { amount: fmtRp(total) }));
  return lines;
}

