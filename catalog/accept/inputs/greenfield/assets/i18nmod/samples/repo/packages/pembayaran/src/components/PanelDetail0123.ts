// pembayaran/components/PanelDetail0123.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDetail0123(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pembayaran.count.stores",
      items.length,
    ),
  );
  lines.push(t('pembayaran.empty.label', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.label'));
  lines.push(t('pembayaran.list.action'));
  return lines;
}

