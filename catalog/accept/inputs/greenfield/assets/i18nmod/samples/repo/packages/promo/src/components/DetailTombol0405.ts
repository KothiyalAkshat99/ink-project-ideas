// promo/components/DetailTombol0405.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTombol0405(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("promo.form.subtitle"));
  lines.push(t('promo.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.list.help', { amount: fmtRp(total) }));
  return lines;
}

