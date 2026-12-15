// pembayaran/components/DetailRingkasan0231.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRingkasan0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t('pembayaran.detail.note'));
  lines.push(t('pembayaran.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.caption'));
  // TODO: t('pembayaran.error.hint') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.detail.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.note'));
  return lines;
}

