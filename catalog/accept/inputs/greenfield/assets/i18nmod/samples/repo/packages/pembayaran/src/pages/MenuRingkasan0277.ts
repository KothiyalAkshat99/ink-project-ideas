// pembayaran/pages/MenuRingkasan0277.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0277(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.label'));
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push(t(`order.status.${status}`));
  lines.push(t('pembayaran.error.caption', { amount: fmtRp(total) }));
  return lines;
}

