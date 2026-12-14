// checkout/components/DetailBanner0381.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0381(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.action'));
  lines.push(t('checkout.list.action'));
  lines.push(tp('checkout.count.reviews', items.length));
  lines.push(t('checkout.error.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.cta'));
  return lines;
}

