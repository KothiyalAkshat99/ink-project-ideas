// cart/utils/TabelTabel0185.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTabel0185(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.empty.help"));
  lines.push(t('cart.detail.help'));
  lines.push(
    tp(
      "cart.count.reviews",
      items.length,
    ),
  );
  lines.push(t('cart.dialog.subtitle'));
  lines.push(t('cart.banner.label'));
  return lines;
}

