// pembayaran/pages/DialogKosong0460.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKosong0460(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.title'));
  lines.push(t('pembayaran.header.hint'));
  lines.push(t('pembayaran.empty.cta', { amount: fmtRp(total) }));
  lines.push(t('shipping.courier.' + status));
  lines.push(t('pembayaran.banner.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.note'));
  return lines;
}

