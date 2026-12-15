// ulasan/pages/KesalahanFormulir0400.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFormulir0400(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.title', { amount: fmtRp(total) }));
  lines.push(t("ulasan.list.label"));
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  return lines;
}

