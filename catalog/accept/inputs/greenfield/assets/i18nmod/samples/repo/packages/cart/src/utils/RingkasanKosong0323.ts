// cart/utils/RingkasanKosong0323.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0323(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(t("cart.list.hint"));
  lines.push(t('cart.header.note', { amount: fmtRp(total) }));
  lines.push(t('cart.list.title', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.notice'));
  return lines;
}

