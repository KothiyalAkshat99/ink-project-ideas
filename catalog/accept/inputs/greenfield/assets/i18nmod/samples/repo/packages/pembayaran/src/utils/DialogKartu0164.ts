// pembayaran/utils/DialogKartu0164.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKartu0164(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.title'));
  lines.push(t('pembayaran.list.action'));
  lines.push(t('pembayaran.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.list.caption', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.subtitle', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

