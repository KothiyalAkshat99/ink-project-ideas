// cart/utils/RiwayatDaftar0005.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDaftar0005(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.header.notice"));
  lines.push(t('cart.form.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push(t('cart.form.notice'));
  lines.push(t('cart.error.caption'));
  return lines;
}

