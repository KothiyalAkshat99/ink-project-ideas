// cart/pages/StatusInfo0148.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusInfo0148(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.title'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  return lines;
}

