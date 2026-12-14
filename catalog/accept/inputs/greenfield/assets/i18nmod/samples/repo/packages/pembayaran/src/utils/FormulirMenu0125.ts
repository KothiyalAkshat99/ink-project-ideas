// pembayaran/utils/FormulirMenu0125.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirMenu0125(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.help'));
  lines.push(t ("pembayaran.form.hint"));
  lines.push(t("pembayaran.dialog.action"));
  lines.push(t('pembayaran.footer.action'));
  lines.push(t ('pembayaran.form.note'));
  return lines;
}

