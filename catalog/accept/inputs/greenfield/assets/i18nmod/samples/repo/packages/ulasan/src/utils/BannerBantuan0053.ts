// ulasan/utils/BannerBantuan0053.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0053(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.banner.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.action'));
  lines.push(t('ulasan.list.hint'));
  return lines;
}

