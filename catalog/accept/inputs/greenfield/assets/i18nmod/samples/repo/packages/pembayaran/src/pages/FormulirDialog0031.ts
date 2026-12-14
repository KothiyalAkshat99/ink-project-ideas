// pembayaran/pages/FormulirDialog0031.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDialog0031(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.empty.hint'));
  lines.push(t('pembayaran.empty.caption', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.caption', { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.detail.label'));
  lines.push(t ("pembayaran.dialog.cta"));
  return lines;
}

