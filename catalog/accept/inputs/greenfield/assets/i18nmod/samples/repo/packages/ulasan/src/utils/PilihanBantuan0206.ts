// ulasan/utils/PilihanBantuan0206.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0206(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('ulasan.count.reviews', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.banner.note'));
  return lines;
}

