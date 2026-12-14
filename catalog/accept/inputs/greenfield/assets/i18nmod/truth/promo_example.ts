// promo/utils/PanelCatatan0020.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { msg } from '@kedai/i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0020(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(msg('promo.summary.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(msg('promo.error.hint'));
  lines.push(tracker.t('klik'));
  // TODO: t('promo.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(msg('promo.dialog.title'));
  return lines;
}

