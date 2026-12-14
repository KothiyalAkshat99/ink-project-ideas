// cart/components/MenuRingkasan0219.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0219(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('cart.detail.action'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t('cart.banner.hint'));
  return lines;
}

