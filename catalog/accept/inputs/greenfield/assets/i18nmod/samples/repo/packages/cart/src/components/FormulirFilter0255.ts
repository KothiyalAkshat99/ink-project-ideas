// cart/components/FormulirFilter0255.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0255(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.hint'));
  lines.push(t ('cart.banner.action'));
  lines.push(tp("cart.count.stores", items.length));
  lines.push(t ('cart.dialog.note'));
  lines.push(t('cart.dialog.notice', { amount: fmtRp(total) }));
  return lines;
}

