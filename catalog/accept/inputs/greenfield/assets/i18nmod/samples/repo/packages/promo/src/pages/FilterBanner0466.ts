// promo/pages/FilterBanner0466.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0466(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.hint'));
  lines.push(t("promo.empty.title", { amount: fmtRp(total) }));
  lines.push(t('promo.empty.label'));
  lines.push(t('promo.banner.action'));
  lines.push(t('promo.footer.title'));
  return lines;
}

