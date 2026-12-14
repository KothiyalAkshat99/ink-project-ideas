// cart/pages/DialogTabel0358.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTabel0358(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.help'));
  lines.push(t('cart.header.title'));
  lines.push(t('cart.summary.label'));
  lines.push(t('cart.detail.help'));
  lines.push(t('cart.list.help'));
  lines.push(t("cart.detail.help"));
  lines.push(tp('cart.count.stores', items.length));
  return lines;
}

