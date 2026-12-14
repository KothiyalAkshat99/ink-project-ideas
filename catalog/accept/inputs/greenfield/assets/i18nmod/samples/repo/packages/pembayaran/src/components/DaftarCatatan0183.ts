// pembayaran/components/DaftarCatatan0183.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.header.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.form.subtitle'));
  return lines;
}

