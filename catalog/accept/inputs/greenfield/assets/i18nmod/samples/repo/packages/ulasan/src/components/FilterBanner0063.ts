// ulasan/components/FilterBanner0063.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0063(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.action'));
  lines.push(t('ulasan.error.help', { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.vouchers', items.length));
  lines.push(t('ulasan.form.cta'));
  // TODO: t('ulasan.form.notice') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.banner.caption'));
  return lines;
}

