// checkout/components/FormulirFormulir0108.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFormulir0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.empty.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("checkout.summary.label", { amount: fmtRp(total) }));
  lines.push(t('checkout.error.caption'));
  lines.push(t('checkout.empty.help'));
  lines.push(t('checkout.dialog.label'));
  return lines;
}

