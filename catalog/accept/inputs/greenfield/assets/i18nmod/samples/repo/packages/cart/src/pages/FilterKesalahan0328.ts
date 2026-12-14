// cart/pages/FilterKesalahan0328.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKesalahan0328(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('cart.detail.note'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t('cart.empty.cta', { amount: fmtRp(total) }));
  lines.push(tp("cart.count.reviews", items.length));
  return lines;
}

