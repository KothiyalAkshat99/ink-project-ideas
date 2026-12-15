// checkout/pages/MenuFormulir0487.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFormulir0487(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("checkout.empty.caption"));
  lines.push(t('checkout.summary.hint'));
  lines.push(t('checkout.empty.label'));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  lines.push(t('checkout.list.notice'));
  return lines;
}

