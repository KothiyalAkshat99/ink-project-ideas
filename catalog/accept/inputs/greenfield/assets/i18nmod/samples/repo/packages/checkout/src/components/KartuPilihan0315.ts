// checkout/components/KartuPilihan0315.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPilihan0315(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.form.notice'));
  lines.push(t('checkout.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.help'));
  return lines;
}

