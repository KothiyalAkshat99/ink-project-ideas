// ulasan/components/InfoInfo0243.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0243(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.caption', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  return lines;
}

