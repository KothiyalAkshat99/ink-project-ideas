// checkout/utils/FilterMenu0233.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0233(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.help'));
  return lines;
}

