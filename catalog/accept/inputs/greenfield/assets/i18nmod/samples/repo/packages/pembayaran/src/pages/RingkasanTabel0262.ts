// pembayaran/pages/RingkasanTabel0262.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0262(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.form.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.caption', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.label'));
  lines.push(t('pembayaran.form.action', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.subtitle'));
  lines.push(tp("pembayaran.count.stores", items.length));
  return lines;
}

