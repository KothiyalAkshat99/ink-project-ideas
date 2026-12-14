// toko/utils/StatusCatatan0185.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusCatatan0185(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.header.note'));
  lines.push(t('toko.header.subtitle'));
  lines.push(t('toko.list.note'));
  lines.push(t('toko.dialog.cta'));
  lines.push(t('toko.list.action'));
  lines.push(t('toko.list.subtitle', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

