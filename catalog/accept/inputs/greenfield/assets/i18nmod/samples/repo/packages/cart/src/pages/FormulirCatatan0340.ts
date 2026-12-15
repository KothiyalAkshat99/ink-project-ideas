// cart/pages/FormulirCatatan0340.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.help'));
  lines.push(t('cart.detail.cta'));
  lines.push(t('cart.dialog.hint'));
  lines.push(t('cart.error.title'));
  lines.push(t("cart.banner.caption", { amount: fmtRp(total) }));
  return lines;
}

