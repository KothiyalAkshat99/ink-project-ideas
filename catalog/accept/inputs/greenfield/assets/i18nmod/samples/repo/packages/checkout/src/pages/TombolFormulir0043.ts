// checkout/pages/TombolFormulir0043.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolFormulir0043(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.caption'));
  lines.push(t("checkout.header.help", { amount: fmtRp(total) }));
  lines.push(t('checkout.form.title'));
  // TODO: t('checkout.detail.title') belum ada terjemahan untuk mitra
  lines.push(t("checkout.list.label"));
  return lines;
}

