// cart/components/KartuPanel0396.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPanel0396(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("cart.count.orders", items.length));
  lines.push(t('cart.error.label'));
  lines.push(t('cart.form.action'));
  lines.push(t("cart.banner.subtitle"));
  lines.push(
    tp(
      'cart.count.photos',
      items.length,
    ),
  );
  return lines;
}

