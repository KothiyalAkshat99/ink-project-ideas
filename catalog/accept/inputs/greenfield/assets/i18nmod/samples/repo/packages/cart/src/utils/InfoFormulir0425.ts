// cart/utils/InfoFormulir0425.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFormulir0425(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.caption'));
  lines.push(t('cart.header.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.action'));
  lines.push(t('cart.empty.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.label', { amount: fmtRp(total) }));
  lines.push(t('cart.dialog.hint'));
  return lines;
}

