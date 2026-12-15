// promo/components/RiwayatStatus0027.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatStatus0027(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.hint'));
  // TODO: t('promo.list.action') belum ada terjemahan untuk mitra
  // TODO: t('promo.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.cta', { amount: fmtRp(total) }));
  // TODO: t('promo.form.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.banner.notice'));
  return lines;
}

