// cart/components/FilterRingkasan0234.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRingkasan0234(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.summary.hint"));
  lines.push(t('cart.list.label'));
  lines.push(t('cart.form.subtitle'));
  lines.push(t('cart.detail.label'));
  lines.push(t('cart.dialog.title'));
  lines.push(t('cart.summary.subtitle', { amount: fmtRp(total) }));
  return lines;
}

