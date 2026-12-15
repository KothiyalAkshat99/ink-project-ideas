// cart/pages/CatatanInfo0436.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanInfo0436(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.label'));
  lines.push(tp("cart.count.vouchers", items.length));
  lines.push(t('cart.form.help'));
  lines.push(t("cart.footer.caption"));
  lines.push(t('cart.summary.cta'));
  return lines;
}

