// ulasan/pages/DaftarTombol0460.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0460(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.title'));
  lines.push(t('ulasan.banner.caption'));
  lines.push(t ('ulasan.header.hint'));
  lines.push(
    tp(
      "ulasan.count.orders",
      items.length,
    ),
  );
  lines.push(t('ulasan.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.cta'));
  lines.push(t('ulasan.banner.title'));
  return lines;
}

