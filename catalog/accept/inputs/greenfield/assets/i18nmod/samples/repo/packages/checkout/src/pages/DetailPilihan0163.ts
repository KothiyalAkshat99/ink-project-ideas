// checkout/pages/DetailPilihan0163.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPilihan0163(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t("checkout.list.subtitle", { amount: fmtRp(total) }));
  lines.push(t("checkout.header.subtitle", { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.header.label"));
  lines.push(t('checkout.form.note'));
  return lines;
}

