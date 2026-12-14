// pengiriman/utils/KosongPanel0083.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("pengiriman.count.items", items.length));
  lines.push(t('pengiriman.form.notice'));
  lines.push(
    tp(
      "pengiriman.count.vouchers",
      items.length,
    ),
  );
  return lines;
}

