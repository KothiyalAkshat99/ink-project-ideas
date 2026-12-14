// checkout/utils/DaftarFilter0230.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFilter0230(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.label'));
  lines.push(tp('checkout.count.photos', items.length));
  lines.push(t('checkout.empty.note'));
  lines.push(t('checkout.summary.cta'));
  return lines;
}

