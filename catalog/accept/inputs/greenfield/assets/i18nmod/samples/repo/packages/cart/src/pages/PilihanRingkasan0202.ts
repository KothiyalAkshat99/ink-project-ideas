// cart/pages/PilihanRingkasan0202.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRingkasan0202(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.help'));
  lines.push(t('cart.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.caption'));
  lines.push(t('cart.error.title'));
  lines.push(t('cart.banner.cta'));
  lines.push(
    tp(
      'cart.count.items',
      items.length,
    ),
  );
  lines.push(t("cart.list.title"));
  return lines;
}

