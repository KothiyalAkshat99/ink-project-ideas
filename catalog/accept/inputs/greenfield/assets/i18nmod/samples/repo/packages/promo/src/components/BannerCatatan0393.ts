// promo/components/BannerCatatan0393.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerCatatan0393(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.note', { amount: fmtRp(total) }));
  lines.push(t('promo.header.subtitle'));
  // TODO: t('promo.form.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.list.note'));
  // TODO: t('promo.summary.note') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('promo.header.action'));
  return lines;
}

