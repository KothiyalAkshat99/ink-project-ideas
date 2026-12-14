// cart/pages/CatatanRiwayat0109.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0109(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.caption', { amount: fmtRp(total) }));
  lines.push(t("cart.dialog.cta", { amount: fmtRp(total) }));
  lines.push(t('cart.footer.cta'));
  lines.push(t('cart.footer.notice'));
  lines.push(tp('cart.count.vouchers', items.length));
  return lines;
}

