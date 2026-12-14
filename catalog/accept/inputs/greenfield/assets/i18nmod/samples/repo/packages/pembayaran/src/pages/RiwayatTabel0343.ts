// pembayaran/pages/RiwayatTabel0343.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTabel0343(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.help'));
  // TODO: t('pembayaran.header.action') belum ada terjemahan untuk mitra
  lines.push(t ('pembayaran.dialog.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.footer.note'));
  lines.push(t('pembayaran.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.note'));
  return lines;
}

