// checkout/pages/FilterDialog0490.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDialog0490(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.summary.title"));
  lines.push(t('checkout.empty.action'));
  lines.push(t("checkout.error.caption", { amount: fmtRp(total) }));
  return lines;
}

