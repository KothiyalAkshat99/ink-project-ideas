// cart/pages/FilterCatatan0145.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0145(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.title'));
  lines.push(t('cart.form.label'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t('cart.footer.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.dialog.hint', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

