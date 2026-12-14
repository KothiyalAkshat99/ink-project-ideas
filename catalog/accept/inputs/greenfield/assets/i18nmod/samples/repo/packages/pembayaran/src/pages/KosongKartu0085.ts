// pembayaran/pages/KosongKartu0085.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKartu0085(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.subtitle'));
  return lines;
}

