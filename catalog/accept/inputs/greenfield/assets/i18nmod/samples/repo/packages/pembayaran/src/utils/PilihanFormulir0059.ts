// pembayaran/utils/PilihanFormulir0059.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.subtitle'));
  lines.push(
    tp(
      "pembayaran.count.orders",
      items.length,
    ),
  );
  lines.push(t('pembayaran.summary.cta'));
  lines.push(tp('pembayaran.count.stores', items.length));
  return lines;
}

