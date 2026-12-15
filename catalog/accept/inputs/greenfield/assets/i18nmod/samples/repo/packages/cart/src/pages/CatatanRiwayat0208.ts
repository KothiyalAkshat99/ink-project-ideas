// cart/pages/CatatanRiwayat0208.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0208(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.subtitle'));
  // TODO: t('cart.form.caption') belum ada terjemahan untuk mitra
  lines.push(tp('cart.count.photos', items.length));
  lines.push(t('cart.list.note'));
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  lines.push(tp("cart.count.vouchers", items.length));
  return lines;
}

