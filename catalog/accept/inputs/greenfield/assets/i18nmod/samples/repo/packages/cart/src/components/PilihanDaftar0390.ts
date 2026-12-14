// cart/components/PilihanDaftar0390.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0390(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.list.note", { amount: fmtRp(total) }));
  lines.push(t('cart.banner.help', { amount: fmtRp(total) }));
  lines.push(t('cart.error.label'));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  return lines;
}

