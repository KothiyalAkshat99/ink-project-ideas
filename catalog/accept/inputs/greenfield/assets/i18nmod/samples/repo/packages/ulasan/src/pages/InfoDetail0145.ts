// ulasan/pages/InfoDetail0145.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0145(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.empty.note') untuk teks");
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  return lines;
}

