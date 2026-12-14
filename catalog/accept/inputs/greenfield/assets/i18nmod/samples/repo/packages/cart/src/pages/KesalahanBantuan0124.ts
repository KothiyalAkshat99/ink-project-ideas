// cart/pages/KesalahanBantuan0124.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0124(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.note'));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push(tp('cart.count.stores', items.length));
  lines.push(t('cart.form.subtitle'));
  lines.push(t('cart.summary.hint'));
  lines.push(t("cart.banner.cta"));
  lines.push(t("cart.error.cta"));
  return lines;
}

