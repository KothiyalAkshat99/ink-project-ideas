// promo/pages/FilterInfo0013.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterInfo0013(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.action'));
  // TODO: t('promo.empty.cta') belum ada terjemahan untuk mitra
  lines.push(t('promo.list.subtitle'));
  // TODO: t('promo.error.notice') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.note', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.hint'));
  lines.push(t('promo.error.help'));
  return lines;
}

