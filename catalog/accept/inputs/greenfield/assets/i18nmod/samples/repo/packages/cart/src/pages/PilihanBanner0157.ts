// cart/pages/PilihanBanner0157.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0157(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("cart.detail.title"));
  lines.push(t("cart.empty.notice", { amount: fmtRp(total) }));
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.list.help'));
  lines.push(
    tp(
      'cart.count.reviews',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

