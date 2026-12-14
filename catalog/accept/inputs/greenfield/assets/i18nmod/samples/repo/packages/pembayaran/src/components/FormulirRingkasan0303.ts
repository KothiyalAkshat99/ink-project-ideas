// pembayaran/components/FormulirRingkasan0303.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRingkasan0303(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.form.title", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.cta'));
  lines.push(t('pembayaran.error.label'));
  // TODO: t('pembayaran.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(t ('pembayaran.form.label'));
  return lines;
}

