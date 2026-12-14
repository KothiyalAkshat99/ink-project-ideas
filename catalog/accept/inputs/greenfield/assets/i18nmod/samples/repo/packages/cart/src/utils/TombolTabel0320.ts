// cart/utils/TombolTabel0320.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTabel0320(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.help', { amount: fmtRp(total) }));
  lines.push(t("cart.banner.note"));
  lines.push(t('cart.form.cta'));
  lines.push(t('cart.banner.hint'));
  return lines;
}

