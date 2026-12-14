// checkout/utils/FormulirPanel0368.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPanel0368(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.empty.label", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.summary.notice') belum ada terjemahan untuk mitra
  // TODO: t('checkout.summary.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

