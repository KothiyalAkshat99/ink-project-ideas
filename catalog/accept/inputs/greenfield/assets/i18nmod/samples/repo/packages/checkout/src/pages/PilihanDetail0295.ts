// checkout/pages/PilihanDetail0295.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0295(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.hint', { amount: fmtRp(total) }));
  return lines;
}

