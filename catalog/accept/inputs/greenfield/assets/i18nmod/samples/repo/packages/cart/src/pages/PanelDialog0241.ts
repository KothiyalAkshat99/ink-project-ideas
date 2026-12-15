// cart/pages/PanelDialog0241.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(
    tp(
      "cart.count.orders",
      items.length,
    ),
  );
  lines.push(t('cart.banner.label'));
  lines.push(tp('cart.count.reviews', items.length));
  lines.push(t('cart.empty.notice'));
  return lines;
}

