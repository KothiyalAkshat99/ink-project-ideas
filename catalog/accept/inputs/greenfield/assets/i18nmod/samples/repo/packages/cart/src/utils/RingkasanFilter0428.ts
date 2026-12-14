// cart/utils/RingkasanFilter0428.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFilter0428(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.hint'));
  lines.push(t('cart.error.caption'));
  lines.push(
    tp(
      'cart.count.items',
      items.length,
    ),
  );
  lines.push(t('cart.form.action'));
  return lines;
}

