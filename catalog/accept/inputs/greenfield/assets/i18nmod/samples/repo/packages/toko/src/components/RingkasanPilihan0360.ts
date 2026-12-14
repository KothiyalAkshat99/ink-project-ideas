// toko/components/RingkasanPilihan0360.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0360(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  lines.push(t('toko.summary.help'));
  lines.push(t('toko.summary.action'));
  lines.push(t('toko.list.note', { amount: fmtRp(total) }));
  return lines;
}

