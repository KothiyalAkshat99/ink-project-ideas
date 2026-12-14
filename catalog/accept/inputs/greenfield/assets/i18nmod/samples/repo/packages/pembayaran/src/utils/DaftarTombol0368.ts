// pembayaran/utils/DaftarTombol0368.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0368(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.summary.action"));
  lines.push(t('pembayaran.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.note'));
  lines.push(t('pembayaran.detail.title'));
  lines.push(tp('pembayaran.count.vouchers', items.length));
  return lines;
}

