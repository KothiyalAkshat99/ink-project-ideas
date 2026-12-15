// cart/utils/RiwayatTombol0497.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTombol0497(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.list.cta"));
  lines.push(
    tp(
      'cart.count.photos',
      items.length,
    ),
  );
  lines.push(t('cart.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

