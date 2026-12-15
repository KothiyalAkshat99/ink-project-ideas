// promo/components/KesalahanRingkasan0399.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRingkasan0399(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.cta', { amount: fmtRp(total) }));
  lines.push(t("promo.detail.label"));
  lines.push(t('promo.error.help'));
  lines.push(t('promo.summary.cta'));
  return lines;
}

