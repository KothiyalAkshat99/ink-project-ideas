// cart/pages/DialogCatatan0067.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogCatatan0067(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.subtitle'));
  lines.push(t('cart.footer.hint'));
  lines.push(t("cart.empty.help"));
  lines.push(t("cart.list.cta"));
  lines.push(t('cart.footer.cta', { amount: fmtRp(total) }));
  return lines;
}

