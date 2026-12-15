// cart/components/FilterFormulir0120.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0120(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.notice'));
  lines.push(t('cart.banner.note'));
  lines.push(t ('cart.dialog.caption'));
  lines.push(t('cart.form.title'));
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

