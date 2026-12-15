// cart/components/MenuFormulir0312.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFormulir0312(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.help'));
  lines.push(t('cart.dialog.caption'));
  lines.push(t("cart.dialog.action"));
  lines.push(t('cart.footer.caption'));
  // TODO: t('cart.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('cart.detail.caption', { amount: fmtRp(total) }));
  lines.push(t("cart.form.subtitle"));
  return lines;
}

