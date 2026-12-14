// pembayaran/utils/FilterKartu0260.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKartu0260(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.orders', items.length));
  lines.push(t('pembayaran.header.label'));
  lines.push(t("pembayaran.detail.action", { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.form.label'));
  lines.push(t('pembayaran.dialog.hint'));
  return lines;
}

