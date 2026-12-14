// promo/pages/FilterKartu0340.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKartu0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.list.notice') belum ada terjemahan untuk mitra
  // TODO: t('promo.empty.caption') belum ada terjemahan untuk mitra
  // TODO: t('promo.detail.cta') belum ada terjemahan untuk mitra
  // TODO: t('promo.detail.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.hint', { amount: fmtRp(total) }));
  // TODO: t('promo.detail.notice') belum ada terjemahan untuk mitra
  return lines;
}

