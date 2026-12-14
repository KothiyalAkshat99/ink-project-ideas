// cart/components/MenuDialog0402.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDialog0402(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.reviews', items.length));
  lines.push(t ("cart.form.notice"));
  lines.push(t('cart.detail.title', { amount: fmtRp(total) }));
  lines.push(t('cart.list.help'));
  lines.push(t('cart.detail.subtitle'));
  return lines;
}

