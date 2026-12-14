// promo/components/FilterDaftar0438.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0438(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.subtitle'));
  lines.push(t('promo.banner.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.title', { amount: fmtRp(total) }));
  lines.push(t("promo.form.label"));
  return lines;
}

