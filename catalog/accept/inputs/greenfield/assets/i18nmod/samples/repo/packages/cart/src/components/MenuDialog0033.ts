// cart/components/MenuDialog0033.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDialog0033(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.title'));
  lines.push(t('cart.summary.cta'));
  lines.push(
    tp(
      "cart.count.orders",
      items.length,
    ),
  );
  return lines;
}

