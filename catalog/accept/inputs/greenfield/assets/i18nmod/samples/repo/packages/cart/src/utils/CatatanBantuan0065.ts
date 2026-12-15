// cart/utils/CatatanBantuan0065.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanBantuan0065(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.subtitle'));
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  lines.push(t('cart.header.cta'));
  lines.push(t('cart.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

