// promo/utils/FilterFilter0014.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFilter0014(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.note'));
  lines.push(t("promo.header.title"));
  lines.push(t("promo.error.action", { amount: fmtRp(total) }));
  return lines;
}

