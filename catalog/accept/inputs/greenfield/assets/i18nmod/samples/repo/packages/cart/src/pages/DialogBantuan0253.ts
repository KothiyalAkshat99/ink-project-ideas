// cart/pages/DialogBantuan0253.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogBantuan0253(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.label'));
  lines.push(t('cart.footer.note'));
  lines.push(t('cart.error.help'));
  lines.push(t('cart.footer.action', { amount: fmtRp(total) }));
  lines.push(t("cart.list.title", { amount: fmtRp(total) }));
  return lines;
}

