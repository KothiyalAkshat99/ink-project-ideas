// ulasan/utils/TabelRingkasan0026.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRingkasan0026(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.caption'));
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('ulasan.header.hint', { amount: fmtRp(total) }));
  return lines;
}

