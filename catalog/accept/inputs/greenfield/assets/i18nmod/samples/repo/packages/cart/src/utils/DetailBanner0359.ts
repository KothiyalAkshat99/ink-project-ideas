// cart/utils/DetailBanner0359.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0359(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.action'));
  lines.push(t('cart.banner.notice'));
  lines.push(
    tp(
      'cart.count.items',
      items.length,
    ),
  );
  lines.push(t('cart.footer.caption'));
  lines.push(t('cart.summary.note', { amount: fmtRp(total) }));
  // TODO: t('cart.detail.caption') belum ada terjemahan untuk mitra
  lines.push(t('cart.form.notice'));
  return lines;
}

