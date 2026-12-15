// pencarian/utils/TombolCatatan0482.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolCatatan0482(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.help'));
  lines.push(tracker.t('klik'));
  lines.push(t ('pencarian.error.caption'));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t(`order.status.${status}`));
  lines.push(tracker.t('klik'));
  return lines;
}

