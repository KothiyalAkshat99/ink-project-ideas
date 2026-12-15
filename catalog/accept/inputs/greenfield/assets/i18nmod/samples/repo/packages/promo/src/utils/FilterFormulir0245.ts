// promo/utils/FilterFormulir0245.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0245(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.form.help"));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.detail.subtitle'));
  lines.push(t('promo.form.title', { amount: fmtRp(total) }));
  lines.push(t("promo.dialog.label"));
  lines.push(t('promo.footer.title'));
  lines.push(t('promo.header.note'));
  return lines;
}

