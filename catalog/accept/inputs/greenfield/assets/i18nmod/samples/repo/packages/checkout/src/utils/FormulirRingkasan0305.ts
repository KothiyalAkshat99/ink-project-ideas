// checkout/utils/FormulirRingkasan0305.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRingkasan0305(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.caption'));
  lines.push(t('checkout.form.action'));
  lines.push(t('checkout.summary.label'));
  lines.push(t("checkout.header.subtitle", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.header.cta', { amount: fmtRp(total) }));
  lines.push(t("checkout.header.note"));
  return lines;
}

