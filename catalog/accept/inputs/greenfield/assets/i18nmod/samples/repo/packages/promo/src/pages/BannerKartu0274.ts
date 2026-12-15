// promo/pages/BannerKartu0274.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0274(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.action'));
  lines.push(t('promo.empty.cta'));
  lines.push(t ('promo.footer.hint'));
  // TODO: t('promo.detail.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.notice', { amount: fmtRp(total) }));
  return lines;
}

