// pencarian/utils/FilterPanel0227.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPanel0227(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pencarian.footer.title"));
  lines.push(t('pencarian.banner.label', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  return lines;
}

