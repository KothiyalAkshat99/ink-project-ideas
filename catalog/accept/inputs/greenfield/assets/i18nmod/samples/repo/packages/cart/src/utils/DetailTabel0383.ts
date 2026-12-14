// cart/utils/DetailTabel0383.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0383(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.help', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.cta', { amount: fmtRp(total) }));
  return lines;
}

