// promo/pages/BantuanKartu0154.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKartu0154(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.notice'));
  lines.push(t("promo.error.title"));
  lines.push(t("promo.detail.action", { amount: fmtRp(total) }));
  lines.push(t('promo.form.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.error.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}

