// cart/utils/KartuRingkasan0170.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRingkasan0170(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.form.hint"));
  lines.push(
    tp(
      'cart.count.photos',
      items.length,
    ),
  );
  lines.push(t('cart.error.note', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.label'));
  lines.push(t('cart.footer.subtitle'));
  return lines;
}

