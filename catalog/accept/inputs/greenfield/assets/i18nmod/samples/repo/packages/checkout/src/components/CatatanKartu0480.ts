// checkout/components/CatatanKartu0480.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0480(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tp('checkout.count.orders', items.length));
  lines.push(t('checkout.empty.action'));
  lines.push(t("checkout.list.action"));
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

