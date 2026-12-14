// cart/pages/MenuCatatan0388.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0388(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.error.notice', { amount: fmtRp(total) }));
  lines.push(t("cart.banner.action"));
  lines.push(t('cart.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.note', { amount: fmtRp(total) }));
  return lines;
}

