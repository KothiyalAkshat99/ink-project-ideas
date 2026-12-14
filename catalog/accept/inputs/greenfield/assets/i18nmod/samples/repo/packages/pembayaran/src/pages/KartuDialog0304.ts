// pembayaran/pages/KartuDialog0304.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0304(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.hint'));
  lines.push(t('pembayaran.form.note'));
  lines.push(t('pembayaran.error.subtitle'));
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t('pembayaran.form.hint', { amount: fmtRp(total) }));
  return lines;
}

