// ulasan/utils/InfoBantuan0230.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBantuan0230(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.form.help'));
  lines.push(t('ulasan.footer.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.error.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

