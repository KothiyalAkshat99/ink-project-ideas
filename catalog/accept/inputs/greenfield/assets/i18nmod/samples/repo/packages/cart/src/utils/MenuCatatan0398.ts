// cart/utils/MenuCatatan0398.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.list.title"));
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.empty.subtitle'));
  lines.push(t ('cart.banner.caption'));
  return lines;
}

