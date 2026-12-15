// cart/components/PilihanKosong0342.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKosong0342(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.notice'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t('cart.empty.notice'));
  lines.push(t('cart.footer.subtitle'));
  return lines;
}

