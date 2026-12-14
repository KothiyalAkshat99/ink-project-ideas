// shared/utils/StatusPanel0041.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0041(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.hint'));
  lines.push(
    tp(
      'shared.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('shared.form.notice'));
  lines.push(tp('shared.count.reviews', items.length));
  // TODO: t('shared.banner.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

