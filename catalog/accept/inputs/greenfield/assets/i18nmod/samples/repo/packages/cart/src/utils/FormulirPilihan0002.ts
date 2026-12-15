// cart/utils/FormulirPilihan0002.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0002(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.caption'));
  lines.push(t('cart.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t("cart.empty.label"));
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(t('cart.banner.notice', { amount: fmtRp(total) }));
  return lines;
}

