// toko/utils/CatatanStatus0368.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0368(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('toko.header.cta', { amount: fmtRp(total) }));
  lines.push(t ('toko.error.label'));
  lines.push(tracker.t('klik'));
  lines.push(tp('toko.count.vouchers', items.length));
  lines.push(t('toko.header.help'));
  lines.push(t('toko.form.notice'));
  return lines;
}

