// cart/utils/TabelRingkasan0416.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRingkasan0416(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.label'));
  lines.push(t("cart.detail.title", { amount: fmtRp(total) }));
  lines.push(t("cart.banner.note"));
  lines.push(tp("cart.count.orders", items.length));
  return lines;
}

