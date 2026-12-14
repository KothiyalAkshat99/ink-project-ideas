// pembayaran/pages/StatusDaftar0346.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDaftar0346(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.note', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.photos', items.length));
  lines.push(t('pembayaran.empty.cta'));
  lines.push(t('pembayaran.form.note'));
  lines.push(t('pembayaran.banner.cta'));
  lines.push(t('pembayaran.header.title'));
  // TODO: t('pembayaran.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

