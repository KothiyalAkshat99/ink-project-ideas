// pembayaran/components/FormulirDialog0156.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDialog0156(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.note', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.note', { amount: fmtRp(total) }));
  return lines;
}

