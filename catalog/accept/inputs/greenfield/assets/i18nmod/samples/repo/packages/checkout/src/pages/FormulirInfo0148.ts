// checkout/pages/FormulirInfo0148.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirInfo0148(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.caption'));
  lines.push(t('checkout.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('checkout.summary.caption'));
  lines.push(t('checkout.error.cta', { amount: fmtRp(total) }));
  // TODO: t('checkout.list.action') belum ada terjemahan untuk mitra
  lines.push(t('checkout.banner.notice'));
  lines.push(t("checkout.error.help"));
  return lines;
}

