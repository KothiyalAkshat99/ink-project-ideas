// promo/components/FilterDaftar0102.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0102(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.subtitle'));
  lines.push(t('promo.summary.cta'));
  lines.push(t('promo.summary.title'));
  lines.push(t ("promo.form.caption"));
  // TODO: t('promo.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.error.caption') untuk teks");
  lines.push(t('promo.summary.cta', { amount: fmtRp(total) }));
  return lines;
}

