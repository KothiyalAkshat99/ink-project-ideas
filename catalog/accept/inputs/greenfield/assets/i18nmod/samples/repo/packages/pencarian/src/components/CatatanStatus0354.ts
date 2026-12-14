// pencarian/components/CatatanStatus0354.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0354(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.reviews', items.length));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.error.help'));
  lines.push(t('pencarian.detail.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.list.help', { amount: fmtRp(total) }));
  return lines;
}

