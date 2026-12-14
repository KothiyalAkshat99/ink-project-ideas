// ulasan/utils/PilihanKartu0296.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0296(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('ulasan.banner.notice'));
  lines.push(t ('ulasan.header.subtitle'));
  lines.push(t('ulasan.detail.subtitle'));
  lines.push(t('ulasan.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.hint', { amount: fmtRp(total) }));
  return lines;
}

