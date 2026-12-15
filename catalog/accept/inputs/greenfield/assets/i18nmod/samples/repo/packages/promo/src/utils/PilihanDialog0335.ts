// promo/utils/PilihanDialog0335.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDialog0335(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.title'));
  lines.push(t('promo.empty.note'));
  lines.push(t("promo.footer.notice"));
  lines.push(t('promo.error.cta'));
  lines.push(t('promo.footer.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.header.label', { amount: fmtRp(total) }));
  lines.push(t("promo.detail.help", { amount: fmtRp(total) }));
  return lines;
}

