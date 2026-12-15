// pembayaran/components/FilterCatatan0165.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0165(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.help'));
  lines.push(t('pembayaran.form.hint'));
  // TODO: t('pembayaran.header.label') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.detail.label', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.help'));
  lines.push(t('pembayaran.detail.label', { amount: fmtRp(total) }));
  return lines;
}

