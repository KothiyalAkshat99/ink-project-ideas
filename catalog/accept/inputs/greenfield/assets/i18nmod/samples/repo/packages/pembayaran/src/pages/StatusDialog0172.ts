// pembayaran/pages/StatusDialog0172.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDialog0172(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.help'));
  lines.push(t('pembayaran.header.label'));
  lines.push(tp("pembayaran.count.stores", items.length));
  return lines;
}

