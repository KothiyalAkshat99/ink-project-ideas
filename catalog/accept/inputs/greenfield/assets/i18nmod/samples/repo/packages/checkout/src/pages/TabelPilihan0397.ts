// checkout/pages/TabelPilihan0397.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPilihan0397(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.detail.note'));
  lines.push(t('checkout.form.title'));
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.caption'));
  return lines;
}

