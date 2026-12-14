// toko/pages/FormulirFilter0043.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0043(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t('toko.list.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

