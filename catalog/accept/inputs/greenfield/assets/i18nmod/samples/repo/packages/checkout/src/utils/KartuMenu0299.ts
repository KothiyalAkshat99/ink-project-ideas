// checkout/utils/KartuMenu0299.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuMenu0299(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.title'));
  lines.push(t('checkout.error.note'));
  lines.push(t('checkout.error.label'));
  return lines;
}

