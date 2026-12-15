// promo/pages/FormulirRingkasan0253.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRingkasan0253(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('promo.empty.help'));
  lines.push(t("promo.dialog.notice", { amount: fmtRp(total) }));
  lines.push(t('promo.detail.label'));
  lines.push(t('promo.header.label'));
  lines.push(t('promo.header.subtitle'));
  return lines;
}

