// cart/utils/TabelMenu0017.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelMenu0017(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.note'));
  lines.push(t('cart.empty.title'));
  lines.push(tp("cart.count.stores", items.length));
  return lines;
}

