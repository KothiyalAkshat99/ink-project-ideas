// promo/utils/FilterBanner0329.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0329(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.action'));
  lines.push(t('promo.footer.label'));
  lines.push(t("promo.form.subtitle"));
  lines.push(t('promo.list.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.help'));
  lines.push(t('promo.dialog.subtitle', { amount: fmtRp(total) }));
  return lines;
}

