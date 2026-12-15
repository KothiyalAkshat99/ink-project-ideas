// cart/utils/DetailDialog0182.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDialog0182(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.caption', { amount: fmtRp(total) }));
  lines.push(t ('cart.empty.cta'));
  lines.push(t('cart.list.help'));
  return lines;
}

