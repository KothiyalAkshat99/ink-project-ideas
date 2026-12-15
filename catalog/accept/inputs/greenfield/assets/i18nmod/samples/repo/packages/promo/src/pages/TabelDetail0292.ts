// promo/pages/TabelDetail0292.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDetail0292(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.footer.title"));
  lines.push(t("promo.footer.notice", { amount: fmtRp(total) }));
  lines.push(t('promo.empty.notice'));
  lines.push(t ('promo.empty.cta'));
  lines.push(t('promo.banner.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.form.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

