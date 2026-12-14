// pembayaran/pages/StatusBantuan0226.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0226(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("pembayaran.count.stores", items.length));
  lines.push(t('pembayaran.list.cta'));
  lines.push(t('pembayaran.error.title'));
  lines.push(t('pembayaran.list.note', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.banner.action') belum ada terjemahan untuk mitra
  return lines;
}

