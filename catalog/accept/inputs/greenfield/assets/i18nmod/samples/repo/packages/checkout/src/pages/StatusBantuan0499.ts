// checkout/pages/StatusBantuan0499.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0499(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.caption'));
  lines.push(t('checkout.detail.label'));
  return lines;
}

