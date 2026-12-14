// pencarian/components/RingkasanPilihan0432.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0432(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.label'));
  lines.push(t('pencarian.error.help'));
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  return lines;
}

