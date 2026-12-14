// ulasan/components/StatusTabel0078.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTabel0078(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.subtitle'));
  lines.push(t('ulasan.error.title'));
  lines.push(t('ulasan.dialog.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.footer.note'));
  lines.push(t('ulasan.dialog.help', { amount: fmtRp(total) }));
  return lines;
}

