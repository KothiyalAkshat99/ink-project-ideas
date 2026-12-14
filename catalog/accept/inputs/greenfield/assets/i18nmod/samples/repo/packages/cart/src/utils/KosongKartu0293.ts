// cart/utils/KosongKartu0293.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKartu0293(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.cta'));
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(t('cart.banner.action'));
  lines.push(t('cart.dialog.caption'));
  lines.push(t('cart.banner.hint', { amount: fmtRp(total) }));
  lines.push(t("cart.dialog.title", { amount: fmtRp(total) }));
  return lines;
}

