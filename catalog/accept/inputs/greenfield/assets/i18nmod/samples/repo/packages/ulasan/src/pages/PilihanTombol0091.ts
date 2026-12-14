// ulasan/pages/PilihanTombol0091.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0091(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.list.label'));
  lines.push(t('ulasan.footer.notice'));
  lines.push(t('ulasan.form.cta'));
  lines.push(t('ulasan.error.action'));
  lines.push(t('ulasan.banner.action'));
  return lines;
}

