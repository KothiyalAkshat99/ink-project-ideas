// checkout/pages/KosongInfo0241.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongInfo0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('checkout.count.orders', items.length));
  lines.push(t('checkout.summary.label'));
  lines.push(tp('checkout.count.items', items.length));
  lines.push(t('checkout.detail.subtitle'));
  lines.push(t('checkout.list.note'));
  return lines;
}

