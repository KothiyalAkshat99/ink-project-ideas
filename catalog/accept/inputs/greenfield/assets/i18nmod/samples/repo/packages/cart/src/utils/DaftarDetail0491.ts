// cart/utils/DaftarDetail0491.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDetail0491(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.summary.subtitle'));
  lines.push(t("cart.detail.action", { amount: fmtRp(total) }));
  lines.push(t('cart.header.label', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.photos', items.length));
  lines.push(t('cart.banner.action', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.cta'));
  return lines;
}

