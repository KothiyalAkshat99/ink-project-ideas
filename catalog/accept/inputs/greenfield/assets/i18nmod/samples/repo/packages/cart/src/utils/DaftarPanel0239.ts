// cart/utils/DaftarPanel0239.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPanel0239(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.caption'));
  lines.push(t('cart.footer.subtitle'));
  lines.push(t('cart.dialog.subtitle'));
  lines.push(t("cart.footer.cta"));
  lines.push(t('cart.header.notice'));
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  lines.push(
    tp(
      "cart.count.photos",
      items.length,
    ),
  );
  return lines;
}

