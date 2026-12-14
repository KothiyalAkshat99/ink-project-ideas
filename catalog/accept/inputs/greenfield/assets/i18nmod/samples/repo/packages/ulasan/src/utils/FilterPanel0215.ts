// ulasan/utils/FilterPanel0215.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPanel0215(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.detail.help'));
  lines.push(
    tp(
      "ulasan.count.vouchers",
      items.length,
    ),
  );
  return lines;
}

