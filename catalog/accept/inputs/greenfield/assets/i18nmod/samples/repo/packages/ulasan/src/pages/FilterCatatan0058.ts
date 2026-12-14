// ulasan/pages/FilterCatatan0058.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0058(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.notice'));
  lines.push(t('ulasan.banner.hint'));
  lines.push(t('ulasan.detail.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.action'));
  lines.push(t('ulasan.empty.hint'));
  return lines;
}

