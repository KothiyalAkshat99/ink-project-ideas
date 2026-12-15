// cart/pages/RiwayatKartu0013.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0013(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('cart.empty.subtitle'));
  lines.push(t('cart.banner.cta'));
  lines.push(t('cart.empty.title'));
  lines.push(t('cart.banner.caption'));
  return lines;
}

