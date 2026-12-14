// pembayaran/pages/PilihanDaftar0142.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0142(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.header.note'));
  lines.push(t('pembayaran.form.help'));
  lines.push(
    tp(
      'pembayaran.count.orders',
      items.length,
    ),
  );
  lines.push(t('pembayaran.summary.notice', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.error.caption') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.header.subtitle', { amount: fmtRp(total) }));
  return lines;
}

