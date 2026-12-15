// promo/utils/PanelDaftar0413.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0413(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.summary.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.empty.action'));
  lines.push(t('promo.summary.cta'));
  // TODO: t('promo.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t('promo.list.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

