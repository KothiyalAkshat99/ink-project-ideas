// ulasan/pages/DetailCatatan0202.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0202(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "ulasan.count.orders",
      items.length,
    ),
  );
  lines.push(t('ulasan.footer.subtitle'));
  lines.push(t('ulasan.footer.title'));
  lines.push(t('ulasan.summary.cta', { amount: fmtRp(total) }));
  return lines;
}

