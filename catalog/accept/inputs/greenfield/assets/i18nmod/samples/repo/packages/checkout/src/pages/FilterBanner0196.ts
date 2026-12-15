// checkout/pages/FilterBanner0196.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0196(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.notice'));
  lines.push(t('checkout.error.hint'));
  lines.push(t('checkout.empty.help', { amount: fmtRp(total) }));
  return lines;
}

