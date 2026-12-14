// cart/pages/FormulirFormulir0418.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFormulir0418(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.hint'));
  lines.push(t('cart.detail.hint'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t('cart.error.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.label'));
  return lines;
}

