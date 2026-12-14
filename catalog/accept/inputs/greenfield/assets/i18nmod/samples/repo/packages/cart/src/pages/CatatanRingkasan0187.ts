// cart/pages/CatatanRingkasan0187.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRingkasan0187(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.label'));
  lines.push(t('cart.list.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.dialog.help', { amount: fmtRp(total) }));
  return lines;
}

