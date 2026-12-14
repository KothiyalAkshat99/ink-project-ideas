// toko/utils/KartuFormulir0440.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuFormulir0440(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t('toko.empty.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.detail.caption', { amount: fmtRp(total) }));
  return lines;
}

