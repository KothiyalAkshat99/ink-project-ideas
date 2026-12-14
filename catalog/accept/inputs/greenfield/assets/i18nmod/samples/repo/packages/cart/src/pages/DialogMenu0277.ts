// cart/pages/DialogMenu0277.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogMenu0277(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.list.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.dialog.label'));
  return lines;
}

