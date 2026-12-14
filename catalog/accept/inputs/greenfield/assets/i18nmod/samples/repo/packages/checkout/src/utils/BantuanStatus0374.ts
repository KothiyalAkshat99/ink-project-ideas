// checkout/utils/BantuanStatus0374.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanStatus0374(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.label'));
  lines.push(
    tp(
      "checkout.count.orders",
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.notice'));
  return lines;
}

