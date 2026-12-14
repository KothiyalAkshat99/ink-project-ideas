// pencarian/components/RiwayatBanner0243.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBanner0243(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  lines.push(
    tp(
      "pencarian.count.items",
      items.length,
    ),
  );
  return lines;
}

