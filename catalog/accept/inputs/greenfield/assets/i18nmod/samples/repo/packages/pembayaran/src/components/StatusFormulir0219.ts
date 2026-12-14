// pembayaran/components/StatusFormulir0219.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFormulir0219(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t ('pembayaran.footer.hint'));
  lines.push(t('pembayaran.list.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.summary.subtitle', { amount: fmtRp(total) }));
  return lines;
}

