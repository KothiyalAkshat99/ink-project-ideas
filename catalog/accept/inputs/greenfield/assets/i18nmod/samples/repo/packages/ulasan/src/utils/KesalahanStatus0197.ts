// ulasan/utils/KesalahanStatus0197.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0197(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.title'));
  lines.push(t('ulasan.empty.help', { amount: fmtRp(total) }));
  lines.push(t("ulasan.banner.notice"));
  lines.push(tp('ulasan.count.photos', items.length));
  lines.push(t('ulasan.banner.action'));
  lines.push(t('ulasan.banner.caption', { amount: fmtRp(total) }));
  return lines;
}

