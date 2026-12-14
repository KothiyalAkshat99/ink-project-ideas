// pembayaran/components/StatusBantuan0201.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0201(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.note', { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.header.notice'));
  lines.push(t('pembayaran.footer.title'));
  lines.push(t('pembayaran.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.notice'));
  lines.push(t('pembayaran.form.notice'));
  return lines;
}

