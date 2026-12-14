// ulasan/pages/BannerBantuan0076.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0076(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.caption'));
  lines.push(t('ulasan.form.cta'));
  lines.push(t('ulasan.header.title'));
  return lines;
}

