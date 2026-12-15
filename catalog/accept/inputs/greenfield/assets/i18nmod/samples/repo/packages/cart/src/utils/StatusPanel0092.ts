// cart/utils/StatusPanel0092.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0092(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.title'));
  lines.push(t('cart.detail.caption'));
  lines.push(t("cart.header.hint"));
  lines.push(t('cart.empty.caption'));
  lines.push(t('cart.banner.label', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.stores', items.length));
  lines.push(t("cart.header.hint"));
  return lines;
}

