// pengiriman/pages/DialogMenu0175.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogMenu0175(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.label', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(t('pengiriman.list.action', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.subtitle'));
  return lines;
}

