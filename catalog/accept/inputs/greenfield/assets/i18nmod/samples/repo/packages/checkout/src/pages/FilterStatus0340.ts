// checkout/pages/FilterStatus0340.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterStatus0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.title'));
  lines.push(t('checkout.banner.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.header.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.action'));
  return lines;
}

