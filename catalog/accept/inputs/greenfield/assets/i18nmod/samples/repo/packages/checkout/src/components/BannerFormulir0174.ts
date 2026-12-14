// checkout/components/BannerFormulir0174.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFormulir0174(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.cta', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  lines.push(t("checkout.detail.hint"));
  lines.push(
    tp(
      'checkout.count.photos',
      items.length,
    ),
  );
  lines.push(tp('checkout.count.reviews', items.length));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  return lines;
}

