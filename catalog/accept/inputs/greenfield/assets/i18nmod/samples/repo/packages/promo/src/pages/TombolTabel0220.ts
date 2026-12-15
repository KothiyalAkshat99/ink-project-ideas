// promo/pages/TombolTabel0220.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTabel0220(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.empty.title", { amount: fmtRp(total) }));
  lines.push(t('promo.error.cta', { amount: fmtRp(total) }));
  // TODO: t('promo.empty.label') belum ada terjemahan untuk mitra
  lines.push(t("promo.error.help"));
  // TODO: t('promo.list.notice') belum ada terjemahan untuk mitra
  // TODO: t('promo.footer.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

