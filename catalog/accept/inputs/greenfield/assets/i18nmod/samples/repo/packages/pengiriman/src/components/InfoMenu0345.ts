// pengiriman/components/InfoMenu0345.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0345(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t('pengiriman.form.cta', { amount: fmtRp(total) }));
  lines.push(t('shipping.courier.' + status));
  return lines;
}

