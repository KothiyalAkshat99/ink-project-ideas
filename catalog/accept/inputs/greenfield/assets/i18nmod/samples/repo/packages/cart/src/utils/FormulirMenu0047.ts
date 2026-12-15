// cart/utils/FormulirMenu0047.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirMenu0047(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.title', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.stores', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.error.caption'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t ('cart.form.help'));
  return lines;
}

