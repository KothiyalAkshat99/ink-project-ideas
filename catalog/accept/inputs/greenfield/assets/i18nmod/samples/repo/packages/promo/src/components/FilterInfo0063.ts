// promo/components/FilterInfo0063.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterInfo0063(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.action'));
  lines.push(t("promo.summary.help"));
  lines.push(t('promo.dialog.note', { amount: fmtRp(total) }));
  lines.push(t('promo.error.hint'));
  lines.push(t('promo.banner.subtitle'));
  return lines;
}

