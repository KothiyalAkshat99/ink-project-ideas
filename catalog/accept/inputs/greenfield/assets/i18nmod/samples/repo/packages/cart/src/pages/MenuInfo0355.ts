// cart/pages/MenuInfo0355.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuInfo0355(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("cart.list.notice"));
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('cart.summary.cta'));
  lines.push(t('cart.header.title'));
  lines.push(t('cart.empty.help'));
  lines.push(t('cart.dialog.caption'));
  return lines;
}

