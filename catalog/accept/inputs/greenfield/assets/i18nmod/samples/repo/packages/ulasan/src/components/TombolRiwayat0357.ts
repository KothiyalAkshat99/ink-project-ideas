// ulasan/components/TombolRiwayat0357.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0357(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.header.note"));
  lines.push(t("ulasan.summary.help"));
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  return lines;
}

