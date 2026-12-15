// cart/components/DialogTabel0309.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0309(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.subtitle'));
  lines.push(t("cart.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push(t('cart.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.list.hint'));
  return lines;
}

