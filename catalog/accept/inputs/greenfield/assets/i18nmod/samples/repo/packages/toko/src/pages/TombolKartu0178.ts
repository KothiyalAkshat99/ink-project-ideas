// toko/pages/TombolKartu0178.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0178(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.vouchers', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.header.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.hint'));
  lines.push(t ('toko.dialog.note'));
  lines.push(t('toko.header.action'));
  return lines;
}

