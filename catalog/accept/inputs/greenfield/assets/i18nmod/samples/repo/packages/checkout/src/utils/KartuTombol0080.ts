// checkout/utils/KartuTombol0080.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0080(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.help', { amount: fmtRp(total) }));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('errors.payment.' + status));
  lines.push(t('checkout.detail.caption'));
  return lines;
}

