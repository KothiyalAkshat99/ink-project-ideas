// checkout/utils/StatusFormulir0104.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFormulir0104(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.error.cta') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.label'));
  lines.push(t("checkout.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  lines.push(t('checkout.error.caption'));
  return lines;
}

