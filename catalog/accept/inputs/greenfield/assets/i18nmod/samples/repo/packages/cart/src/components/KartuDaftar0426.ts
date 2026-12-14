// cart/components/KartuDaftar0426.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDaftar0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.caption'));
  lines.push(t('cart.error.help', { amount: fmtRp(total) }));
  lines.push(t('cart.form.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.help'));
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('cart.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.help', { amount: fmtRp(total) }));
  return lines;
}

