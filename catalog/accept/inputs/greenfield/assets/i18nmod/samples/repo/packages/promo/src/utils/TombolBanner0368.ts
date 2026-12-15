// promo/utils/TombolBanner0368.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBanner0368(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t('promo.list.hint', { amount: fmtRp(total) }));
  // TODO: t('promo.footer.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.note'));
  lines.push(t('promo.banner.note'));
  return lines;
}

