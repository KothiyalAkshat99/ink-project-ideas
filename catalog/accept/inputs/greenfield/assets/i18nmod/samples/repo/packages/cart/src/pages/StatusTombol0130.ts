// cart/pages/StatusTombol0130.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0130(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.help'));
  lines.push(t('cart.dialog.label'));
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(t("cart.form.notice", { amount: fmtRp(total) }));
  lines.push(t('cart.error.title'));
  return lines;
}

