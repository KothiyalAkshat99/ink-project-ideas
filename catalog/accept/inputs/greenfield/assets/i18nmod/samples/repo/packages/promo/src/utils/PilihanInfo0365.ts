// promo/utils/PilihanInfo0365.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanInfo0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t("promo.header.caption", { amount: fmtRp(total) }));
  lines.push(t("promo.summary.help"));
  // TODO: t('promo.empty.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("promo.form.action"));
  // TODO: t('promo.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.list.label', { amount: fmtRp(total) }));
  return lines;
}

