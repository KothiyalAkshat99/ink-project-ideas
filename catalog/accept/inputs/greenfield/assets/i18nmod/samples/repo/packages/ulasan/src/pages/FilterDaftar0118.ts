// ulasan/pages/FilterDaftar0118.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0118(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "ulasan.count.stores",
      items.length,
    ),
  );
  return lines;
}

