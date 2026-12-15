// checkout/components/MenuDetail0432.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDetail0432(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.subtitle'));
  lines.push(t('checkout.list.hint'));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  return lines;
}

