// ulasan/pages/FilterDaftar0496.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0496(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.action'));
  lines.push(t('ulasan.form.caption', { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.reviews', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t ('ulasan.header.note'));
  lines.push(t('ulasan.banner.help'));
  return lines;
}

