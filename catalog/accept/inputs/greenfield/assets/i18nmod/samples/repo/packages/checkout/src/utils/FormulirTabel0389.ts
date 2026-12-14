// checkout/utils/FormulirTabel0389.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTabel0389(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.detail.notice"));
  lines.push(t('checkout.header.cta', { amount: fmtRp(total) }));
  lines.push(t('checkout.summary.cta'));
  lines.push(t('checkout.detail.subtitle'));
  lines.push(t('checkout.list.label'));
  return lines;
}

