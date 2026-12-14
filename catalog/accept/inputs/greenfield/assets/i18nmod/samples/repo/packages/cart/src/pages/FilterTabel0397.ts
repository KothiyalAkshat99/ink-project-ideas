// cart/pages/FilterTabel0397.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTabel0397(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.caption'));
  lines.push(t('cart.header.title', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.list.hint'));
  lines.push(t('cart.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.dialog.help', { amount: fmtRp(total) }));
  return lines;
}

