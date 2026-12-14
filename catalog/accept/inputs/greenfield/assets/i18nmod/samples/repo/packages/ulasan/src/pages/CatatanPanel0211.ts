// ulasan/pages/CatatanPanel0211.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanPanel0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.subtitle'));
  lines.push(t('ulasan.list.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  lines.push(t('ulasan.footer.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

