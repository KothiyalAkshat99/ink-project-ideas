// checkout/components/DaftarFormulir0357.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFormulir0357(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.detail.title'));
  lines.push(t('checkout.header.label', { amount: fmtRp(total) }));
  lines.push(t("checkout.form.help", { amount: fmtRp(total) }));
  return lines;
}

