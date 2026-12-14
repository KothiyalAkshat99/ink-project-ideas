// pembayaran/utils/FormulirKartu0374.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKartu0374(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.error.title", { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.form.caption'));
  lines.push(t("pembayaran.form.note", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.action'));
  return lines;
}

