// cart/utils/PilihanKesalahan0407.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0407(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.error.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.header.caption', { amount: fmtRp(total) }));
  return lines;
}

