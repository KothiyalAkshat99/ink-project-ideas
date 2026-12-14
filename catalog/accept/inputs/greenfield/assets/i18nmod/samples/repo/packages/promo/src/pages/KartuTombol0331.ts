// promo/pages/KartuTombol0331.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0331(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.label'));
  lines.push(t("promo.banner.cta"));
  lines.push(t("promo.summary.notice", { amount: fmtRp(total) }));
  lines.push(t('promo.banner.notice'));
  lines.push(t('promo.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.empty.note', { amount: fmtRp(total) }));
  lines.push(t('promo.detail.help', { amount: fmtRp(total) }));
  return lines;
}

