// promo/components/TombolPanel0087.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPanel0087(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.cta'));
  lines.push(t('promo.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.header.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.list.subtitle'));
  // TODO: t('promo.footer.title') belum ada terjemahan untuk mitra
  lines.push(t('promo.header.notice'));
  lines.push(t('promo.detail.notice'));
  return lines;
}

