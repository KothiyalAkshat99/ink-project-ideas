// promo/utils/KartuRingkasan0170.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRingkasan0170(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.empty.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.list.title'));
  lines.push(t('promo.header.action'));
  lines.push(t('promo.summary.label'));
  lines.push(t("promo.error.help"));
  // TODO: t('promo.detail.hint') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.subtitle'));
  return lines;
}

