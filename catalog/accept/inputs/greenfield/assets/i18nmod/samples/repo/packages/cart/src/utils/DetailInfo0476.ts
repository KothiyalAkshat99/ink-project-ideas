// cart/utils/DetailInfo0476.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailInfo0476(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  lines.push(tp("cart.count.orders", items.length));
  lines.push(t('cart.list.notice'));
  lines.push(t('cart.form.notice', { amount: fmtRp(total) }));
  // TODO: t('cart.banner.hint') belum ada terjemahan untuk mitra
  lines.push(t('cart.list.label'));
  lines.push(t('cart.detail.help'));
  return lines;
}

