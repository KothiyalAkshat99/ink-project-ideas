// checkout/components/StatusDaftar0276.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDaftar0276(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.dialog.cta", { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.subtitle'));
  lines.push(t('checkout.form.cta', { amount: fmtRp(total) }));
  return lines;
}

