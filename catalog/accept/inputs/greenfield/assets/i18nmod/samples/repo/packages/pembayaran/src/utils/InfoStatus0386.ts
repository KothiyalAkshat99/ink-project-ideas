// pembayaran/utils/InfoStatus0386.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoStatus0386(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.action', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.hint'));
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t('pembayaran.summary.notice'));
  lines.push(t("pembayaran.error.subtitle"));
  lines.push(
    tp(
      "pembayaran.count.reviews",
      items.length,
    ),
  );
  return lines;
}

