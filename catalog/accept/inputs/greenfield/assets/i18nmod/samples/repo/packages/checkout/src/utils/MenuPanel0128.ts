// checkout/utils/MenuPanel0128.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPanel0128(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('checkout.banner.caption'));
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  return lines;
}

