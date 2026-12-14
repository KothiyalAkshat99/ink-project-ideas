// toko/utils/RingkasanMenu0089.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanMenu0089(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  lines.push(t ('toko.footer.label'));
  lines.push(t('toko.summary.help'));
  lines.push(t('toko.form.help'));
  return lines;
}

