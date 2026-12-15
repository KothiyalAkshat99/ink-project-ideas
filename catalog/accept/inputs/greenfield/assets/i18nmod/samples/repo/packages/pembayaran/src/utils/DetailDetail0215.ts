// pembayaran/utils/DetailDetail0215.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0215(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.help'));
  lines.push(tp("pembayaran.count.vouchers", items.length));
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t('pembayaran.header.subtitle'));
  return lines;
}

