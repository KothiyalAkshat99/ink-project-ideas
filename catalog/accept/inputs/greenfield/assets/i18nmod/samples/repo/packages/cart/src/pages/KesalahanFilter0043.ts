// cart/pages/KesalahanFilter0043.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFilter0043(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("cart.error.help"));
  lines.push(t('cart.summary.label'));
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.summary.hint', { amount: fmtRp(total) }));
  return lines;
}

