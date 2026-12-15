// promo/utils/BannerRingkasan0425.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRingkasan0425(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.cta', { amount: fmtRp(total) }));
  lines.push(t("promo.header.label", { amount: fmtRp(total) }));
  lines.push(t('promo.form.help'));
  // TODO: t('promo.form.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.action', { amount: fmtRp(total) }));
  // TODO: t('promo.footer.label') belum ada terjemahan untuk mitra
  lines.push(t ('promo.footer.subtitle'));
  return lines;
}

