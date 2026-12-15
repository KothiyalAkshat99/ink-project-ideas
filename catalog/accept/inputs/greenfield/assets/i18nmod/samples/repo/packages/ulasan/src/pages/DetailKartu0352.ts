// ulasan/pages/DetailKartu0352.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKartu0352(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.label'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.error.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  return lines;
}

