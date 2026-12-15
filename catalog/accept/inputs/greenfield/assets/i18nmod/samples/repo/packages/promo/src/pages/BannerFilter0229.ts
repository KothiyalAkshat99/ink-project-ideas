// promo/pages/BannerFilter0229.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFilter0229(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.notice'));
  lines.push(t('promo.footer.cta', { amount: fmtRp(total) }));
  // TODO: t('promo.header.caption') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.error.note'));
  lines.push(t('promo.header.note'));
  lines.push(tracker.t('klik'));
  return lines;
}

