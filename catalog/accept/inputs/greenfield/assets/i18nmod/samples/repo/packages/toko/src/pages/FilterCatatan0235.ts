// toko/pages/FilterCatatan0235.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0235(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('toko.detail.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.cta'));
  lines.push(tp('toko.count.vouchers', items.length));
  return lines;
}

