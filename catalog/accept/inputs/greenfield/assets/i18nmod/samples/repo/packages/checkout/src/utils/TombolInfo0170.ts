// checkout/utils/TombolInfo0170.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0170(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('checkout.count.items', items.length));
  lines.push(t ("checkout.error.label"));
  lines.push(t("checkout.detail.caption"));
  lines.push(
    tp(
      "checkout.count.vouchers",
      items.length,
    ),
  );
  lines.push(t('checkout.summary.note'));
  lines.push(t("checkout.detail.title"));
  return lines;
}

