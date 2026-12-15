// checkout/pages/FilterBanner0304.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0304(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.subtitle'));
  lines.push(t('checkout.dialog.hint'));
  lines.push(t('checkout.footer.help'));
  lines.push(t('checkout.error.subtitle', { amount: fmtRp(total) }));
  return lines;
}

