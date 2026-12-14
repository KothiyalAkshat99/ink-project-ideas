// checkout/utils/PanelDialog0434.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0434(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("checkout.count.reviews", items.length));
  lines.push(t('checkout.header.caption'));
  lines.push(t('checkout.error.label', { amount: fmtRp(total) }));
  lines.push(t ('checkout.summary.note'));
  return lines;
}

