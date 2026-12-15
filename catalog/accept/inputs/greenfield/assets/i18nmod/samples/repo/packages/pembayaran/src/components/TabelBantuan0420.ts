// pembayaran/components/TabelBantuan0420.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBantuan0420(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.subtitle'));
  lines.push(t('pembayaran.header.note'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      "pembayaran.count.vouchers",
      items.length,
    ),
  );
  return lines;
}

