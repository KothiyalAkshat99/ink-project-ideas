// toko/utils/TabelTombol0443.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTombol0443(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.notice', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

