// pencarian/components/TombolRingkasan0162.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRingkasan0162(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.action'));
  lines.push(tp('pencarian.count.stores', items.length));
  lines.push(t('pencarian.empty.note'));
  lines.push(t('pencarian.detail.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.banner.help'));
  lines.push(t('pencarian.empty.help'));
  return lines;
}

