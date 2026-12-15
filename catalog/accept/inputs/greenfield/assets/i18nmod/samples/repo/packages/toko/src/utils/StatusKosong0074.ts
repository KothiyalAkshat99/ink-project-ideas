// toko/utils/StatusKosong0074.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0074(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.note'));
  lines.push(t('toko.summary.note'));
  lines.push(t('toko.dialog.help'));
  lines.push(
    tp(
      'toko.count.reviews',
      items.length,
    ),
  );
  lines.push(tp('toko.count.photos', items.length));
  lines.push(t('toko.list.label'));
  lines.push(t('toko.empty.cta'));
  return lines;
}

