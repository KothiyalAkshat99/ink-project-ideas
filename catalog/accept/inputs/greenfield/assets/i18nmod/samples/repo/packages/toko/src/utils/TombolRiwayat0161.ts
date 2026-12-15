// toko/utils/TombolRiwayat0161.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0161(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.notice', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.items',
      items.length,
    ),
  );
  lines.push(t('toko.form.caption'));
  lines.push(t('toko.summary.cta', { amount: fmtRp(total) }));
  return lines;
}

