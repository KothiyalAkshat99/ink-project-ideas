// ulasan/components/FilterMenu0309.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0309(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.banner.action'));
  lines.push(t('ulasan.empty.notice'));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

