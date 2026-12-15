// toko/components/StatusKesalahan0282.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0282(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.caption'));
  lines.push(t('toko.error.notice', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.note', { amount: fmtRp(total) }));
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t('toko.list.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

