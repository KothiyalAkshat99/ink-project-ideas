// cart/pages/KartuDialog0298.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0298(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.header.subtitle"));
  lines.push(t('cart.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.action'));
  lines.push(t ('cart.dialog.help'));
  lines.push(t('cart.footer.note', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.note'));
  lines.push(t("cart.form.notice", { amount: fmtRp(total) }));
  return lines;
}

